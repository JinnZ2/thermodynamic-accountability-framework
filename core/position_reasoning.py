"""
position_reasoning.py -- Position Reasoning Trace (PRT v0.1).

Co-authored. CC0. Stdlib only, Python 3.9+. Status: PROPOSED
(spec: docs/position_reasoning_v0.1.md). Builds on denominator_trace.py
(DRT) and position_gradient.py (PGL). Changes neither.

Purpose (from the user, 2026-11-29): show the reasoning steps so that a
statistical reasoner does not jump to "money equals energy for everybody"
regardless of skin color, birth on a reservation, in a poor area, or into a
working-class family. No verdicts; each step is written down so it can be
contested at that step.

Five checks (the sixth, a text checker, is tools/reasoning_trace_check.py):

  1  convert()        no money->energy conversion without a declared position
                      and a rooted rate; averages are labeled ASSUMED
  2  carry()          every move of a value to another scope is a logged hop
                      with a reason and a downgraded grade
  3  coverage_check() who the data leaves out is a term; not observed != zero
  4  summarize() /
     average_check()  an average over mixed positions comes with its spread
  5  trace_lineage()  birth class is the previous generation's ledger;
                      historical transfers sourced or UNLOCATED; the chain
                      stops only at a declared boundary

Unknown is PENDING -> None, never 0 (DCEA R11).

USAGE
  python core/position_reasoning.py            selftest + report
  python core/position_reasoning.py --report   report only
"""
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Optional

try:
    from denominator_trace import (MEASURED, DERIVED, PENDING, TIER, TIER_NAME,
                                   TRANSFER_GRADES)
except ImportError:  # imported as core.position_reasoning
    from core.denominator_trace import (MEASURED, DERIVED, PENDING, TIER, TIER_NAME,
                                        TRANSFER_GRADES)

UNLOCATED = "UNLOCATED"
CONSTRUCTED = "CONSTRUCTED demo value; not a finding"


def _weakest(grades: List[str]) -> str:
    """Weakest tier wins. Inside NOT_MEASURED the first grade seen is kept."""
    worst = max(grades, key=lambda g: TIER[g])
    return worst


# ======================================================= 2. hops (used by 1)
@dataclass
class Hop:
    key: str                # scope field that changes: place, population, cohort, age, unit_of_analysis, ...
    from_: str
    to: str
    reason: str = ""
    grade_after: str = "PROJECTED"


@dataclass
class Value:
    name: str
    value: Optional[float]
    unit: str
    grade: str
    scope: Dict[str, str]   # includes position fields
    source: str = ""
    is_average: bool = False
    gradient_measured_zero: bool = False


def carry(v: Value, target: Dict[str, str], hops: Optional[List[Hop]] = None) -> dict:
    """Move v into target scope. Each differing scope field needs a Hop."""
    hops = hops or []
    by_key = {h.key: h for h in hops}
    flags, used, grades = [], [], [v.grade]
    for k in sorted(set(v.scope) | set(target)):
        a, b = v.scope.get(k), target.get(k)
        if a == b:
            continue
        if b is None:       # target silent on this field: not a hop, but noted
            flags.append(f"TARGET_UNDECLARED:{k}")
            continue
        h = by_key.get(k)
        if h is None:
            flags.append(f"UNLOGGED_HOP:{k} ({a} -> {b})")
            grades.append("ASSUMED")
            continue
        if not h.reason.strip():
            flags.append(f"HOP_WITHOUT_REASON:{k}")
        if h.grade_after not in TRANSFER_GRADES:
            flags.append(f"HOP_GRADE_NOT_ALLOWED:{k}:{h.grade_after}")
            grades.append("ASSUMED")
        else:
            grades.append(h.grade_after)
        used.append(h)
    for h in hops:
        if h.key not in [u.key for u in used] and v.scope.get(h.key) == target.get(h.key):
            flags.append(f"HOP_NOT_NEEDED:{h.key}")
    status = "UNTRACED_TRANSFER" if any(f.startswith("UNLOGGED_HOP") for f in flags) else "TRACED"
    return {"status": status, "hop_count": len(used) + sum(f.startswith("UNLOGGED_HOP") for f in flags),
            "grade": _weakest(grades), "flags": flags, "hops": used}


# ================================================ 1. position before conversion
def convert(usd: float, rate: Value, for_position: Dict[str, str],
            hops: Optional[List[Hop]] = None) -> dict:
    """usd -> MJ for a declared position. Refuses without position or root."""
    if not for_position:
        return {"status": "REFUSED", "reason": "NO_POSITION_DECLARED", "mj": None}
    if not rate.scope or not rate.source:
        return {"status": "REFUSED", "reason": "RATE_HAS_NO_MEASUREMENT_ROOT", "mj": None}
    c = carry(rate, for_position, hops)
    flags, grades = list(c["flags"]), [c["grade"]]
    if rate.is_average:
        flags.append("AVERAGE_RATE_ASSUMED_FOR_POSITION")
        grades.append("ASSUMED")
        if not rate.gradient_measured_zero:
            flags.append("GRADIENT_UNCHECKED: a single rate claims grad kappa = 0")
    mj = None if rate.value is None else usd * rate.value
    status = "PENDING" if mj is None else ("CONVERTED_UNTRACED" if c["status"] != "TRACED" else "CONVERTED")
    return {"status": status, "mj": mj, "grade": _weakest(grades), "hop_count": c["hop_count"],
            "not_measured_grades": sorted({g for g in grades if TIER[g] == 2}), "flags": flags}


# ======================================================== 3. coverage
@dataclass
class Exclusion:
    who: str
    rule: str                       # how the frame drops them
    share: Optional[float] = None   # fraction of the target missing; None = PENDING
    grade: str = PENDING
    source: str = ""


@dataclass
class Coverage:
    dataset: str
    frame: str
    source: str
    exclusions: List[Exclusion] = field(default_factory=list)


def coverage_check(cov: Coverage, target_groups: List[str]) -> dict:
    """Flags target groups the frame drops or undercounts. Not observed != zero."""
    out = []
    for g in target_groups:
        hits = [e for e in cov.exclusions if g.lower() in e.who.lower()]
        for e in hits:
            out.append({"group": g, "flag": "COVERAGE_GAP", "rule": e.rule,
                        "share": e.share, "grade": e.grade,
                        "reading": "absence from this result is NOT_OBSERVED, not zero effect"})
    pending = [e.who for e in cov.exclusions if e.share is None]
    return {"dataset": cov.dataset, "gaps": out, "share_pending": pending,
            "status": "GAPS" if out else "NO_DECLARED_GAP_FOR_TARGET"}


# ======================================================== 4. spread
def summarize(per_position: Dict[str, Optional[float]]) -> dict:
    known = {k: v for k, v in per_position.items() if v is not None}
    pend = sorted(k for k, v in per_position.items() if v is None)
    if not known:
        return {"n": 0, "mean": None, "min": None, "max": None, "ratio": None,
                "pending": pend, "per_position": per_position}
    vals = list(known.values())
    lo, hi = min(vals), max(vals)
    return {"n": len(vals), "mean": None if pend else sum(vals) / len(vals),
            "mean_of_known": sum(vals) / len(vals), "min": lo, "max": hi,
            "ratio": (hi / lo) if lo else None, "pending": pend,
            "per_position": per_position,
            "flags": ["PARTIAL: mean withheld, some positions PENDING"] if pend else []}


def average_check(claim: dict) -> dict:
    """claim: {'mean':..., 'positions_mixed': bool, 'spread': {...} or None, 'per_position': {...} or None}"""
    if not claim.get("positions_mixed"):
        return {"status": "SINGLE_POSITION", "flags": []}
    if claim.get("spread") or claim.get("per_position"):
        return {"status": "SPREAD_REPORTED", "flags": []}
    return {"status": "FLAGGED", "flags": ["AVERAGE_WITHOUT_SPREAD: the gradient is averaged away"]}


# ======================================================== 5. lineage
@dataclass
class HistoricalTransfer:
    what: str
    when: str
    from_: str
    to: str                          # may be UNLOCATED
    magnitude: Optional[float] = None
    unit: str = ""
    grade: str = PENDING
    source: str = ""


@dataclass
class Generation:
    label: str
    born: str
    M0: Optional[float] = None       # money at start
    K0: Optional[float] = None       # built-up stock at start, MJ
    s0: Optional[float] = None       # status position at start
    grade: str = PENDING
    transfers: List[HistoricalTransfer] = field(default_factory=list)


@dataclass
class Lineage:
    position: str
    generations: List[Generation]    # oldest first
    boundary: str = ""               # why the chain stops at the oldest generation


def trace_lineage(l: Lineage) -> dict:
    flags, grades, rows = [], [], []
    if not l.boundary.strip():
        flags.append("UNDECLARED_BOUNDARY: chain stops without saying why")
    for g in l.generations:
        init = {"M0": g.M0, "K0": g.K0, "s0": g.s0}
        miss = [k for k, v in init.items() if v is None]
        grades.append(g.grade)
        for t in g.transfers:
            grades.append(t.grade)
            if not t.source:
                flags.append(f"UNSOURCED_TRANSFER:{g.label}:{t.what}")
            if t.to == UNLOCATED or t.from_ == UNLOCATED:
                flags.append(f"UNLOCATED_PARTY:{g.label}:{t.what}")
            if t.magnitude is None:
                flags.append(f"MAGNITUDE_PENDING:{g.label}:{t.what}")
        rows.append({"generation": g.label, "born": g.born, "initial_pending": miss,
                     "transfers": len(g.transfers)})
    w = _weakest(grades) if grades else PENDING
    return {"position": l.position, "generations": rows, "boundary": l.boundary or None,
            "birth_class_grade": w, "birth_class_tier": TIER_NAME[TIER[w]], "flags": flags}


# ======================================================== roots and fixtures
SRC = {
    "chetty_qje": "https://www.nber.org/system/files/working_papers/w19843/w19843.pdf",
    "census_pes": "https://www.census.gov/newsroom/press-releases/2022/2020-census-estimates-of-undercount-and-overcount.html",
    "richmond": "https://fraser.stlouisfed.org/title/working-papers-federal-reserve-bank-richmond-3942/incarceration-earnings-race-604466",
    "pager": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/",
    "pes_scope": "https://demographics.texas.gov/Resources/TDC/Conference/873b9156-f680-4fdf-bd5a-828252d98dde/20220525_2020CensusCoverageResultsFrom.pdf",
}


def coverage_fixtures() -> Dict[str, Coverage]:
    chetty = Coverage(
        "Chetty et al. 2014 mobility (core sample)",
        "children born 1980-82 with SSN/ITIN, US citizens in 2013, linked to parents via tax filings; "
        "non-filer income from W-2 / 1099-G / SSA-1099",
        SRC["chetty_qje"],
        [Exclusion("children whose parents never filed 1996-2012", "cannot be linked; about 95% of 1980-91 children linked (5% is all unlinked, an upper bound for this rule)",
                   0.05, DERIVED, SRC["chetty_qje"]),
         Exclusion("non-citizens in 2013", "citizenship requirement", None, PENDING, SRC["chetty_qje"]),
         Exclusion("children of parents with zero or negative mean income 1996-2000",
                   "positive-income restriction (1.2% of children)", 0.012, DERIVED, SRC["chetty_qje"]),
         Exclusion("non-filers with self-employment income", "self-employment income coded 0", None,
                   PENDING, SRC["chetty_qje"]),
         Exclusion("parents with no tax return and no information return in a year", "income coded 0 that year",
                   None, PENDING, SRC["chetty_qje"])])
    pes = Coverage(
        "2020 Census, measured by the Post-Enumeration Survey",
        "household population; PES excludes group quarters (prisons, nursing homes, dorms) and Remote Alaska",
        SRC["census_pes"],
        [Exclusion("American Indian or Alaska Native living on reservations", "net undercount 5.64% (SE 2.72)",
                   0.0564, DERIVED, SRC["census_pes"]),
         Exclusion("people in group quarters including prisons", "outside the PES coverage measurement",
                   None, PENDING, SRC["pes_scope"])])
    richmond = Coverage(
        "Richmond Fed WP 21-11 incarceration earnings losses", "NLSY79 born 1957-64, 1980-2014, ~9,600 people",
        SRC["richmond"],
        [Exclusion("Hispanic and Latino respondents", "dropped from the sample", None, PENDING, SRC["richmond"]),
         Exclusion("military sample", "dropped", None, PENDING, SRC["richmond"])])
    pager = Coverage(
        "Pager, Western & Sugie 2004 NYC hiring audit", "250 entry-level jobs from formal listings; men 22-26",
        SRC["pager"],
        [Exclusion("jobs found through informal networks", "formal listings only", None, PENDING, SRC["pager"]),
         Exclusion("women", "all testers men", None, PENDING, SRC["pager"])])
    return {"chetty": chetty, "pes": pes, "richmond": richmond, "pager": pager}


def reservation_candidates() -> List[HistoricalTransfer]:
    """Candidate terms named by the user's framing. No source traced yet: all PENDING."""
    return [HistoricalTransfer("trust land limits use of land as loan collateral", "ongoing", "household", UNLOCATED),
            HistoricalTransfer("distance to jobs raises energy cost to earn a dollar (a)", "ongoing", "household", UNLOCATED),
            HistoricalTransfer("distance and prices raise energy cost per dollar spent (1/b)", "ongoing", "household", UNLOCATED)]


def demo() -> dict:
    """CONSTRUCTED values throughout, except roots named in coverage_fixtures()."""
    national = Value("national MJ per USD", 2.5, "MJ/USD", DERIVED,
                     {"place": "US", "population": "all households", "years": "2023"},
                     source=CONSTRUCTED, is_average=True)
    res_rate = Value("reservation MJ per USD", None, "MJ/USD", PENDING,
                     {"place": "reservation X", "population": "households", "years": "2023"}, source="none yet: PENDING")
    who = {"place": "reservation X", "population": "households", "years": "2023"}
    lineage = Lineage("born on reservation X, 1995", [
        Generation("grandparents", "1935", grade=PENDING,
                   transfers=[HistoricalTransfer("land held in trust; collateral limited", "1930s-", "household", UNLOCATED)]),
        Generation("parents", "1965", grade=PENDING),
        Generation("self", "1995", grade=PENDING)],
        boundary="earlier generations not traced in v0.1")
    return {
        "national_used_unlogged": convert(1000, national, who),
        "national_used_with_hops": convert(1000, national, who, [
            Hop("place", "US", "reservation X", "no reservation-scoped rate measured"),
            Hop("population", "all households", "households", "population label differs")]),
        "position_rate": convert(1000, res_rate, who),
        "no_position": convert(1000, national, {}),
        "spread": summarize({"born_low": 2.0, "born_mid": 2.5, "born_high": 3.0, "reservation X": None}),
        "average_only": average_check({"mean": 2.5, "positions_mixed": True}),
        "coverage_reservation": coverage_check(coverage_fixtures()["pes"], ["reservation", "prison"]),
        "coverage_chetty": coverage_check(coverage_fixtures()["chetty"], ["non-citizens", "never filed"]),
        "lineage": trace_lineage(lineage),
    }


def report() -> str:
    d = demo()
    L = ["PRT v0.1 report -- CONSTRUCTED rates; coverage rows are sourced (see SRC).", ""]
    for k in ("national_used_unlogged", "national_used_with_hops", "position_rate", "no_position"):
        r = d[k]
        L.append(f"  [1/2] {k}: {r['status']} mj={r.get('mj')} grade={r.get('grade')} "
                 f"hops={r.get('hop_count')} flags={r.get('flags', r.get('reason'))}")
    s = d["spread"]
    L.append(f"  [4] spread: n={s['n']} mean={s['mean']} range {s['min']}..{s['max']} ratio={s['ratio']:.2f} "
             f"pending={s['pending']} {s['flags']}")
    L.append(f"  [4] average only: {d['average_only']['flags']}")
    for k in ("coverage_reservation", "coverage_chetty"):
        c = d[k]
        for g in c["gaps"]:
            L.append(f"  [3] {c['dataset']}: {g['group']}: {g['rule']} (share {g['share']}, {g['grade']}) -> {g['reading']}")
    ln = d["lineage"]
    L.append(f"  [5] lineage '{ln['position']}': birth-class grade {ln['birth_class_grade']} "
             f"({ln['birth_class_tier']}); boundary: {ln['boundary']}")
    for f in ln["flags"]:
        L.append(f"        {f}")
    return "\n".join(L)


def selftest() -> bool:
    ok, n = 0, 0

    def t(cond, msg):
        nonlocal ok, n
        n += 1
        if cond:
            ok += 1
        else:
            print("FAIL", msg)

    nat = Value("nat", 2.0, "MJ/USD", MEASURED, {"place": "US"}, source="s", is_average=True)
    loc = Value("loc", 3.0, "MJ/USD", MEASURED, {"place": "A"}, source="s")
    t(convert(10, nat, {})["status"] == "REFUSED", "no position refused")
    t(convert(10, Value("x", 1.0, "MJ/USD", MEASURED, {}, ""), {"place": "A"})["status"] == "REFUSED", "no root refused")
    r = convert(10, loc, {"place": "A"})
    t(r["status"] == "CONVERTED" and r["mj"] == 30 and r["grade"] == MEASURED and r["hop_count"] == 0, "in-scope conversion")
    r = convert(10, nat, {"place": "A"})
    t(r["status"] == "CONVERTED_UNTRACED" and any("UNLOGGED_HOP:place" in f for f in r["flags"]), "unlogged hop flagged")
    t(any(f.startswith("GRADIENT_UNCHECKED") for f in r["flags"]), "average flags gradient")
    t(TIER[r["grade"]] == 2, "average conversion graded NOT_MEASURED")
    r = convert(10, nat, {"place": "A"}, [Hop("place", "US", "A", "no local rate")])
    t(r["status"] == "CONVERTED" and r["hop_count"] == 1 and r["grade"] in TRANSFER_GRADES, "logged hop traced, downgraded")
    r = convert(10, nat, {"place": "A"}, [Hop("place", "US", "A", "")])
    t("HOP_WITHOUT_REASON:place" in r["flags"], "hop without reason flagged")
    r = convert(10, nat, {"place": "A"}, [Hop("place", "US", "A", "x", grade_after=MEASURED)])
    t(any(f.startswith("HOP_GRADE_NOT_ALLOWED") for f in r["flags"]), "hop cannot stay MEASURED")
    r = convert(10, Value("p", None, "MJ/USD", PENDING, {"place": "A"}, "s"), {"place": "A"})
    t(r["status"] == "PENDING" and r["mj"] is None, "pending rate gives None")
    c = carry(loc, {"place": "A", "cohort": "1986"})
    t(c["status"] == "UNTRACED_TRANSFER" and c["hop_count"] == 1, "new scope field needs hop")
    c = carry(Value("v", 1, "u", MEASURED, {"place": "A", "age": "30"}, "s"), {"place": "A"})
    t(c["flags"] == ["TARGET_UNDECLARED:age"] and c["status"] == "TRACED", "target silence noted, not a hop")
    c = carry(loc, {"place": "A"}, [Hop("place", "A", "A", "x")])
    t("HOP_NOT_NEEDED:place" in c["flags"], "spurious hop noted")

    cov = coverage_fixtures()
    k = coverage_check(cov["pes"], ["reservation"])
    t(k["status"] == "GAPS" and k["gaps"][0]["share"] == 0.0564, "PES reservation undercount gap")
    t("NOT_OBSERVED" in k["gaps"][0]["reading"], "gap reads not-observed, not zero")
    t(coverage_check(cov["richmond"], ["Latino"])["status"] == "GAPS", "Richmond drops Latino respondents")
    t(coverage_check(cov["pager"], ["women"])["status"] == "GAPS", "Pager covers men only")
    t(coverage_check(cov["pes"], ["Asian"])["status"] == "NO_DECLARED_GAP_FOR_TARGET", "no gap when none declared")
    t("non-citizens in 2013" in coverage_check(cov["chetty"], ["x"])["share_pending"], "pending shares listed")

    s = summarize({"a": 1.0, "b": 3.0})
    t(s["mean"] == 2.0 and s["ratio"] == 3.0, "spread computed")
    s = summarize({"a": 1.0, "b": None})
    t(s["mean"] is None and s["pending"] == ["b"] and s["flags"], "mean withheld when a position is pending")
    t(summarize({"a": None})["mean"] is None, "all pending")
    t(average_check({"mean": 2, "positions_mixed": True})["status"] == "FLAGGED", "average w/o spread flagged")
    t(average_check({"mean": 2, "positions_mixed": True, "spread": {"min": 1}})["status"] == "SPREAD_REPORTED", "spread passes")
    t(average_check({"mean": 2, "positions_mixed": False})["status"] == "SINGLE_POSITION", "single position passes")

    ln = trace_lineage(Lineage("p", [Generation("g1", "1950", 1, 1, 1, MEASURED)]))
    t(any(f.startswith("UNDECLARED_BOUNDARY") for f in ln["flags"]), "boundary required")
    ln = trace_lineage(Lineage("p", [Generation("g1", "1950", 1, 1, 1, MEASURED,
                                                [HistoricalTransfer("x", "1960", "a", UNLOCATED)])], "b"))
    t(ln["birth_class_grade"] == PENDING and any("UNLOCATED_PARTY" in f for f in ln["flags"])
      and any("UNSOURCED_TRANSFER" in f for f in ln["flags"]), "lineage weakest link and flags")
    ln = trace_lineage(Lineage("p", [Generation("g1", "1950", None, 1, 1, DERIVED)], "b"))
    t(ln["generations"][0]["initial_pending"] == ["M0"] and ln["birth_class_tier"] == "DERIVED", "initial pending listed")

    d = demo()
    t(d["no_position"]["status"] == "REFUSED", "demo refuses")
    t(d["position_rate"]["mj"] is None, "demo reservation rate pending")
    t(all(c.magnitude is None and c.grade == PENDING for c in reservation_candidates()), "candidates pending")
    t(isinstance(report(), str), "report renders")
    print(f"position_reasoning selftest {ok}/{n}")
    return ok == n


if __name__ == "__main__":
    if "--report" in sys.argv:
        print(report())
        sys.exit(0)
    good = selftest()
    print(report())
    sys.exit(0 if good else 1)
