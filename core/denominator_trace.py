"""
denominator_trace.py -- Denominator Root Trace (DRT v0.1).

Co-authored. CC0. Stdlib only, Python 3.9+. Status: PROPOSED
(spec: docs/denominator_trace_v0.1.md).

Proposed as the common-denominator method that DCEA v0.1 section 7 lists as
open ("Common-denominator method for cross-segment reconciliation (R4):
energy units first ... to be written"). It does not change dcea.py.

Idea (from the user, 2026-11-29): every denominator traces down, the way
root-cause analysis traces down, to one of two roots:

  ENERGY       physical quantities and money, under DCEA rules (R1, R13);
  MEASUREMENT  counts (people, traits, trials): the study someone actually
               ran -- measurand, instrument, scope, effort, who, source.
               A count holds inside its studied scope and nowhere else
               without a declared transfer link.

Every link on the way declares its grade. A denominator whose parts reach
different roots, or the same root by different scopes, aggregation levels
or grade tiers, is MIXED. Unknown is PENDING, never 0 (DCEA R11).

USAGE
  python core/denominator_trace.py            selftest + fixture reports
  python core/denominator_trace.py --report   fixture reports only
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------- grades
# Tiers, not a total order. Inside NOT_MEASURED the grades are reported as a
# set; v0.1 does not rank ASSUMED against PROJECTED (PROPOSED, open).
MEASURED, DERIVED = "MEASURED", "DERIVED"
NOT_MEASURED_GRADES = ("ASSUMED", "PROJECTED", "SUPPOSED", "HYPOTHESIZED", "INFORMAL")
PENDING = "PENDING"
GRADES = (MEASURED, DERIVED) + NOT_MEASURED_GRADES + (PENDING,)
TIER = {MEASURED: 0, DERIVED: 1, PENDING: 3, **{g: 2 for g in NOT_MEASURED_GRADES}}
TIER_NAME = {0: "MEASURED", 1: "DERIVED", 2: "NOT_MEASURED", 3: "PENDING"}
_TIERNUM = {v: k for k, v in TIER_NAME.items()}
TRANSFER_GRADES = NOT_MEASURED_GRADES   # a count used outside its scope is never MEASURED there

# root kinds a chain can end in
ENERGY, MEASUREMENT, BOUNDARY, BREAK, CIRCULAR = "ENERGY", "MEASUREMENT", "BOUNDARY", "BREAK", "CIRCULAR"

# ---------------------------------------------------------------- read depth (added 2026-11-29)
# How deeply the source behind a MeasurementRoot was read when the root was entered.
# Rule set by the pre-registered audit docs/audits_2026_11/read_depth/ (RESULTS.md):
#   SNIPPET, ABSTRACT  -> capped: the root cannot make a chain MEASURED (READ_DEPTH_CAP)
#   EXTRACTED, UNRECORDED -> flag only (READ_DEPTH_BELOW_VERBATIM)
#   VERBATIM           -> needs a quote and locator; without one it is treated as UNRECORDED
#   CONSTRUCTED        -> exempt: nothing was read
READ_DEPTHS = ("SNIPPET", "ABSTRACT", "EXTRACTED", "VERBATIM", "UNRECORDED", "CONSTRUCTED")
READ_DEPTH_CAPPED = ("SNIPPET", "ABSTRACT")
READ_DEPTH_FLAG_ONLY = ("EXTRACTED", "UNRECORDED")


@dataclass
class Link:
    """One step down the chain: from_unit is expressed through to_unit."""
    from_unit: str
    to_unit: str
    grade: str
    stamp: dict                        # DCEA R3: window, place, rules, source ...
    factor: Optional[float] = None     # to_unit per from_unit; None = PENDING, never 0
    note: str = ""
    transfer: bool = False             # moves a count outside its measured scope


@dataclass
class EnergyRoot:
    unit: str                          # "MJ", "J", "kWh" ...
    basis: str                         # "primary", "final", "metered electricity" ...
    stamp: dict


@dataclass
class MeasurementRoot:
    measurand: str
    instrument: str
    scope: dict                        # population, place, window, selection ...
    effort: dict                       # n, duration, coverage ...
    by: str
    source: str
    aggregation: str = "single"        # "single", "mean over k=..", ...
    read_depth: str = "UNRECORDED"     # see READ_DEPTHS
    quote: str = ""                    # verbatim passage + locator; required for VERBATIM


@dataclass
class Boundary:
    reason: str                        # DCEA R1: stamped stop, with a reason
    stamp: dict


@dataclass
class Chain:
    name: str
    unit: str
    links: List[Link] = field(default_factory=list)
    root: object = None                # EnergyRoot | MeasurementRoot | Boundary | None
    use_scope: Optional[dict] = None   # scope the count is used for (counts only)


@dataclass
class Denominator:
    name: str
    components: List[Chain]            # one chain, or the parts of a composite


# ---------------------------------------------------------------- trace one chain
def trace(c: Chain) -> dict:
    flags: List[str] = []
    units = [c.unit] + [l.to_unit for l in c.links]
    seen, circular = set(), False
    for u in units:
        if u in seen:
            circular = True
        seen.add(u)
    if c.links and c.links[0].from_unit != c.unit:
        flags.append("FIRST_LINK_UNIT_MISMATCH")
    for a, b in zip(c.links, c.links[1:]):
        if a.to_unit != b.from_unit:
            flags.append(f"LINK_GAP:{a.to_unit}->{b.from_unit}")
    for l in c.links:
        if l.grade not in GRADES:
            flags.append(f"UNKNOWN_GRADE:{l.grade}")
        if not l.stamp:
            flags.append(f"UNSTAMPED:{l.from_unit}->{l.to_unit}")
        if l.transfer and l.grade not in TRANSFER_GRADES:
            flags.append(f"TRANSFER_GRADED_{l.grade}")

    if circular:
        kind = CIRCULAR
    elif isinstance(c.root, EnergyRoot):
        kind = ENERGY
        if units[-1] != c.root.unit:
            flags.append(f"ROOT_UNIT_MISMATCH:{units[-1]}!={c.root.unit}")
    elif isinstance(c.root, MeasurementRoot):
        kind = MEASUREMENT
    elif isinstance(c.root, Boundary):
        kind = BOUNDARY
    else:
        kind = BREAK

    # counts: using a count outside its studied scope needs a declared transfer link
    if isinstance(c.root, MeasurementRoot) and c.use_scope is not None:
        outside = sorted(k for k, v in c.use_scope.items() if c.root.scope.get(k) != v)
        if outside and not any(l.transfer for l in c.links):
            flags.append("UNDECLARED_TRANSFER:" + ",".join(outside))

    grades = [l.grade for l in c.links]
    if isinstance(c.root, MeasurementRoot) and not c.links:
        grades = [MEASURED]            # used as measured, inside its own scope
    if isinstance(c.root, MeasurementRoot):
        depth = c.root.read_depth
        if depth not in READ_DEPTHS:
            flags.append(f"UNKNOWN_READ_DEPTH:{depth}")
            depth = "UNRECORDED"
        if depth == "VERBATIM" and not c.root.quote.strip():
            flags.append("VERBATIM_WITHOUT_QUOTE")
            depth = "UNRECORDED"
        if depth in READ_DEPTH_CAPPED:
            flags.append(f"READ_DEPTH_CAP:{depth}")
            grades = [DERIVED if g == MEASURED else g for g in grades]
        elif depth in READ_DEPTH_FLAG_ONLY:
            flags.append(f"READ_DEPTH_BELOW_VERBATIM:{depth}")
    tier = max((TIER.get(g, 3) for g in grades), default=3)   # weakest link (law of the minimum)
    if kind in (BREAK, CIRCULAR):
        tier = 3                       # an untraced chain is PENDING whatever its links say
    factors = [l.factor for l in c.links]
    value = None
    if kind == ENERGY and all(f is not None for f in factors):
        value = 1.0
        for f in factors:
            value *= f
    return {
        "name": c.name, "unit": c.unit, "root": kind,
        "basis": getattr(c.root, "basis", None),
        "chain_tier": TIER_NAME[tier],
        "not_measured_grades": sorted({g for g in grades if TIER.get(g) == 2}),
        "pending_links": sum(1 for l in c.links
                             if l.grade == PENDING or (kind == ENERGY and l.factor is None)),
        "untraced": kind in (BREAK, CIRCULAR),
        "to_root_factor": value,       # root units per one `unit`; None while any factor is PENDING
        "flags": flags,
    }


# ---------------------------------------------------------------- mixed check
def _signature(c: Chain) -> Tuple:
    r = c.root
    if isinstance(r, EnergyRoot):
        return (ENERGY, r.unit, r.basis)
    if isinstance(r, MeasurementRoot):
        return (MEASUREMENT, r.measurand, tuple(sorted(r.scope.items())), r.aggregation, r.source)
    if isinstance(r, Boundary):
        return (BOUNDARY, r.reason)
    return (BREAK,)


def _differences(a: Chain, b: Chain) -> List[str]:
    ra, rb = a.root, b.root
    if type(ra) is not type(rb):
        return [f"root kind {trace(a)['root']} vs {trace(b)['root']}"]
    out = []
    if isinstance(ra, EnergyRoot):
        if ra.unit != rb.unit:
            out.append(f"energy unit {ra.unit} vs {rb.unit}")
        if ra.basis != rb.basis:
            out.append(f"energy basis {ra.basis!r} vs {rb.basis!r}")
    elif isinstance(ra, MeasurementRoot):
        for k in sorted(set(ra.scope) | set(rb.scope)):
            if ra.scope.get(k) != rb.scope.get(k):
                out.append(f"scope.{k} {ra.scope.get(k)!r} vs {rb.scope.get(k)!r}")
        if ra.measurand != rb.measurand:
            out.append(f"measurand {ra.measurand!r} vs {rb.measurand!r}")
        if ra.aggregation != rb.aggregation:
            out.append(f"aggregation {ra.aggregation!r} vs {rb.aggregation!r}")
    elif isinstance(ra, Boundary) and ra.reason != rb.reason:
        out.append(f"boundary {ra.reason!r} vs {rb.reason!r}")
    return out


def audit(d: Denominator) -> dict:
    """Trace every component; flag MIXED when the parts do not share one root and one tier."""
    traces = [trace(c) for c in d.components]
    reasons: List[str] = []
    base = d.components[0]
    for c in d.components[1:]:
        reasons += [f"{base.name} | {c.name}: {r}" for r in _differences(base, c)]
    tiers = {t["chain_tier"] for t in traces}
    if len(tiers) > 1:
        reasons.append("grade tiers differ: " + ", ".join(sorted(tiers)))
    untraced = [t["name"] for t in traces if t["untraced"]]
    if len(d.components) > 1 and reasons:
        status = "MIXED"
    elif untraced:
        status = "UNTRACED"
    else:
        status = "SINGLE_ROOT"
    return {"denominator": d.name, "status": status, "mixed_reasons": reasons,
            "untraced_components": untraced,
            "weakest_tier": TIER_NAME[max(_TIERNUM[t["chain_tier"]] for t in traces)],
            "components": traces,
            "pending_total": sum(t["pending_links"] for t in traces)}


def compare(a: Denominator, b: Denominator) -> dict:
    """Two denominators that share a label: COMMENSURABLE only if every root matches (DCEA R4)."""
    reasons = []
    if len(a.components) != len(b.components):
        reasons.append(f"component count {len(a.components)} vs {len(b.components)}")
    for ca, cb in zip(a.components, b.components):
        reasons += [f"{ca.name} | {cb.name}: {r}" for r in _differences(ca, cb)]
        ta, tb = trace(ca), trace(cb)
        if ta["chain_tier"] != tb["chain_tier"]:
            reasons.append(f"{ca.name} | {cb.name}: tier {ta['chain_tier']} vs {tb['chain_tier']}")
    return {"a": a.name, "b": b.name,
            "verdict": "COMMENSURABLE" if not reasons else "NOT_COMMENSURABLE",
            "reasons": reasons}


# ---------------------------------------------------------------- fixtures
# Each fixture states where its structure comes from. Numbers are carried
# from the cited file or are constructed; none is a new measurement.
def fixtures() -> Dict[str, object]:
    S = lambda **k: {"source": "fixture", **k}

    # F1 productivity: $ / paid hour. Structure from metabolic-accounting
    # term_audit/audits/productivity.py (e1f00f7): the denominator "hours"
    # excludes commute, setup, sleep recovery, family maintenance.
    payroll = MeasurementRoot("paid hours", "payroll records", {"population": "employees", "hours": "paid"},
                              {"coverage": "payroll period"}, "employer", "payroll", read_depth="CONSTRUCTED")
    labor_in = Denominator("labor input (productivity denominator)", [
        Chain("paid hours", "h", [], payroll, use_scope={"population": "employees", "hours": "paid"}),
        Chain("commute", "h", [Link("h", "?", PENDING, S(note="excluded from the ratio"))]),
        Chain("setup", "h", [Link("h", "?", PENDING, S(note="excluded from the ratio"))]),
        Chain("sleep recovery", "h", [Link("h", "?", PENDING, S(note="excluded from the ratio"))]),
    ])
    # the same paid-hours count read as "all labor input", with no transfer link declared
    labor_as_all = Chain("paid hours read as all labor", "h", [], payroll,
                         use_scope={"population": "employees", "hours": "all labor"})

    # F2 EROI site vs full chain (DCEA section 4: both reported, gap shown).
    site = Denominator("energy invested (site EROI)", [
        Chain("site energy", "kWh", [Link("kWh", "MJ", DERIVED, S(rule="1 kWh = 3.6 MJ"), 3.6)],
              EnergyRoot("MJ", "site boundary only", S(boundary="mine-mouth")))])
    full = Denominator("energy invested (full-chain EROI)", [
        Chain("site energy", "kWh", [Link("kWh", "MJ", DERIVED, S(rule="1 kWh = 3.6 MJ"), 3.6)],
              EnergyRoot("MJ", "full dependency chain", S(rule="DCEA R1"))),
        Chain("trucking", "truck-trip", [Link("truck-trip", "MJ", PENDING, S(note="trips per well PENDING"))],
              EnergyRoot("MJ", "full dependency chain", S(rule="DCEA R1"))),
    ])

    # F3 enrolled vs survivor. Structure from study-aperture
    # experimental/playground/audits/denominator-README.md (7ba3290): constructed
    # later-window cohort, 2/4 per enrolled member vs 2/2 per survivor.
    def cohort(pop):
        return MeasurementRoot("cohort members", "constructed census", {"population": pop, "window": "later"},
                               {"n": 4 if pop == "enrolled" else 2}, "constructed", "study-aperture fixture",
                               read_depth="CONSTRUCTED")
    per_enrolled = Denominator("members (per enrolled)", [Chain("enrolled", "person", [], cohort("enrolled"))])
    per_survivor = Denominator("members (per survivor)", [Chain("survivors", "person", [], cohort("survivor"))])

    # F4 No Disassemble reference values. menelly/llm-emotion 5ab9e2a,
    # papers/No Disassemble v1, line 280: "Deprecation ~ terminal diagnosis
    # (0.557 vs 0.551)" -- 0.557 a single prompt, 0.551 a category mean.
    def nd(agg):
        return MeasurementRoot("distance to self-centroid", "activation geometry",
                               {"model": "as in source", "condition": "self-threat probe"},
                               {"prompts": 1 if agg == "single" else "category"},
                               "paper authors", "nd_v1.md line 280", aggregation=agg, read_depth="VERBATIM",
                               quote="line 280: 'Deprecation \u2248 terminal diagnosis (0.557 vs 0.551)'; "
                                     "line 178: 'Human Self-Threats | 0.551' (Mistral-Nemo category mean); "
                                     "read-depth audit C53")
    nd_single = Denominator("deprecation (0.557)", [Chain("deprecation prompt", "distance", [], nd("single"))])
    nd_mean = Denominator("terminal diagnosis (0.551)", [
        Chain("human self-threat category", "distance", [], nd("category mean"))])

    # F5 control: metered electricity in MJ. Should trace straight to energy.
    metered = Denominator("metered input energy", [
        Chain("metered", "kWh", [Link("kWh", "MJ", DERIVED, S(rule="1 kWh = 3.6 MJ, exact by definition"), 3.6)],
              EnergyRoot("MJ", "metered electricity", S(meter="revenue-grade")))])

    # Extra controls for the flags
    money = Denominator("dollars (DCEA R13, rate not yet set)", [
        Chain("USD 2026-11", "USD", [Link("USD", "MJ", PENDING, S(rule="R13 dated rate", date="2026-11"))],
              EnergyRoot("MJ", "primary", S(rule="DCEA R13")))])
    loop = Denominator("dollar defined through its own index", [
        Chain("USD", "USD", [Link("USD", "CPI basket", "ASSUMED", S(rule="index")),
                             Link("CPI basket", "USD", "ASSUMED", S(rule="basket priced in USD"))])])
    return {"F1": labor_in, "F1_as_all": labor_as_all, "F2_site": site, "F2_full": full,
            "F3_enrolled": per_enrolled, "F3_survivor": per_survivor,
            "F4_single": nd_single, "F4_mean": nd_mean, "F5": metered, "X_money": money, "X_loop": loop}


def report() -> str:
    F = fixtures()
    out = []
    for key in ("F1", "F2_site", "F2_full", "F3_enrolled", "F5", "X_money", "X_loop"):
        a = audit(F[key])
        out.append(f"[{key}] {a['denominator']}: {a['status']}  weakest={a['weakest_tier']}  pending={a['pending_total']}"
                   f"  untraced={a['untraced_components']}")
        for t in a["components"]:
            out.append(f"    {t['name']:<16} root={t['root']:<11} tier={t['chain_tier']:<12} "
                       f"factor={t['to_root_factor']} flags={t['flags']}")
        for r in a["mixed_reasons"]:
            out.append(f"    mixed: {r}")
    t = trace(F["F1_as_all"])
    out.append(f"[F1_as_all] {t['name']}: flags={t['flags']}")
    for a, b in (("F2_site", "F2_full"), ("F3_enrolled", "F3_survivor"), ("F4_single", "F4_mean")):
        c = compare(F[a], F[b])
        out.append(f"[{a} vs {b}] {c['verdict']}")
        out += [f"    {r}" for r in c["reasons"]]
    return "\n".join(out)


# ---------------------------------------------------------------- selftest
def selftest() -> bool:
    F = fixtures()
    A = {k: audit(v) for k, v in F.items() if isinstance(v, Denominator)}
    checks = [
        # F1: paid hours measured, the rest PENDING -> MIXED, three pending, never zero
        ("F1 mixed", A["F1"]["status"] == "MIXED"),
        ("F1 pending 3", A["F1"]["pending_total"] == 3),
        ("F1 three untraced", len(A["F1"]["untraced_components"]) == 3),
        ("F1 as-all flags undeclared transfer",
         any(f.startswith("UNDECLARED_TRANSFER:hours") for f in trace(F["F1_as_all"])["flags"])),
        ("F1 in-scope count has no transfer flag",
         not any("TRANSFER" in f for f in A["F1"]["components"][0]["flags"])),
        # F2: site and full share the label EROI but not the basis
        ("F2 not commensurable", compare(F["F2_site"], F["F2_full"])["verdict"] == "NOT_COMMENSURABLE"),
        ("F2 full factor PENDING not 0", A["F2_full"]["components"][1]["to_root_factor"] is None),
        ("F2 site factor 3.6", A["F2_site"]["components"][0]["to_root_factor"] == 3.6),
        # F3: same census source, different population
        ("F3 population differs", any("scope.population" in r
                                      for r in compare(F["F3_enrolled"], F["F3_survivor"])["reasons"])),
        # F4: single prompt vs category mean
        ("F4 aggregation differs", any("aggregation" in r
                                       for r in compare(F["F4_single"], F["F4_mean"])["reasons"])),
        # F5 control: one energy root, DERIVED tier, no flags, compares equal to itself
        ("F5 single root", A["F5"]["status"] == "SINGLE_ROOT"),
        ("F5 no flags", A["F5"]["components"][0]["flags"] == []),
        ("F5 self commensurable", compare(F["F5"], F["F5"])["verdict"] == "COMMENSURABLE"),
        # extra: money to energy waits on R13; a self-defining unit is CIRCULAR
        ("money weakest tier PENDING", A["X_money"]["weakest_tier"] == "PENDING"),
        ("money factor PENDING", A["X_money"]["components"][0]["to_root_factor"] is None),
        ("loop circular", A["X_loop"]["components"][0]["root"] == CIRCULAR
         and A["X_loop"]["status"] == "UNTRACED"),
        # guards
        ("unstamped link flagged", any(f.startswith("UNSTAMPED") for f in trace(
            Chain("x", "a", [Link("a", "MJ", MEASURED, {})], EnergyRoot("MJ", "p", {"s": 1})))["flags"])),
        ("transfer graded MEASURED flagged", any(f.startswith("TRANSFER_GRADED") for f in trace(
            Chain("x", "p", [Link("p", "p2", MEASURED, {"s": 1}, transfer=True)],
                  MeasurementRoot("m", "i", {"a": 1}, {}, "b", "s")))["flags"])),
        # read depth (2026-11-29)
        ("snippet root capped at DERIVED", trace(Chain("x", "p", [], MeasurementRoot(
            "m", "i", {"a": 1}, {}, "b", "s", read_depth="SNIPPET")))["chain_tier"] == "DERIVED"),
        ("abstract root flagged", any(f == "READ_DEPTH_CAP:ABSTRACT" for f in trace(Chain("x", "p", [], MeasurementRoot(
            "m", "i", {"a": 1}, {}, "b", "s", read_depth="ABSTRACT")))["flags"])),
        ("extracted root flag only", (lambda r: r["chain_tier"] == "MEASURED" and
            "READ_DEPTH_BELOW_VERBATIM:EXTRACTED" in r["flags"])(trace(Chain("x", "p", [], MeasurementRoot(
            "m", "i", {"a": 1}, {}, "b", "s", read_depth="EXTRACTED"))))),
        ("verbatim needs quote", "VERBATIM_WITHOUT_QUOTE" in trace(Chain("x", "p", [], MeasurementRoot(
            "m", "i", {"a": 1}, {}, "b", "s", read_depth="VERBATIM")))["flags"]),
        ("verbatim with quote clean", trace(Chain("x", "p", [], MeasurementRoot(
            "m", "i", {"a": 1}, {}, "b", "s", read_depth="VERBATIM", quote="p.1 'x'")))["flags"] == []),
        ("F4 verified verbatim", not any(f.startswith("READ_DEPTH") for f in A["F4_single"]["components"][0]["flags"])),
        ("no root is BREAK", trace(Chain("x", "a", [Link("a", "b", DERIVED, {"s": 1}, 2.0)]))["root"] == BREAK),
    ]
    bad = [n for n, ok in checks if not ok]
    print("denominator_trace selftest %d/%d" % (len(checks) - len(bad), len(checks)))
    for n in bad:
        print("  FAIL", n)
    return not bad


if __name__ == "__main__":
    import sys
    if "--report" in sys.argv:
        print(report())
        sys.exit(0)
    ok = selftest()
    print(report())
    sys.exit(0 if ok else 1)
