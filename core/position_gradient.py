"""
position_gradient.py -- Position-gradient money/energy ledger (PGL v0.1).

Co-authored. CC0. Stdlib only, Python 3.9+. Status: PROPOSED
(spec: docs/position_gradient_v0.1.md). Builds on core/denominator_trace.py.

Direction from the user (2026-11-29):
  * there is no single money->energy rate; it depends on who you are
    (birthplace, family, skin color as others respond to it, culture,
    current status and whether you can hold it);
  * loss events (incarceration and others) hit some positions more often,
    so the same effort and money is kept for a shorter time;
  * higher positions can buy protection (lobbying, legislation) and push
    energy costs onto others while keeping their dollar.

What this file does: holds those terms as declared coefficients, each with
a grade and a measurement root, and computes what can be computed from
them. It never fills a missing coefficient: a PENDING input gives None.
Externalized cost is conserved: it lands on a named ledger or on
UNLOCATED, never disappears. Every number in the demo is CONSTRUCTED.

USAGE
  python core/position_gradient.py            selftest + demo report
  python core/position_gradient.py --report   demo report only
"""
import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional

try:
    from denominator_trace import PENDING, Chain, Denominator, MeasurementRoot, compare
except ImportError:  # imported as core.position_gradient
    from core.denominator_trace import PENDING, Chain, Denominator, MeasurementRoot, compare

UNLOCATED = "UNLOCATED"   # externalized cost whose bearer is not yet identified


@dataclass
class Coef:
    value: Optional[float]                 # None = PENDING, never 0
    grade: str                             # MEASURED / DERIVED / ASSUMED / ... / PENDING / CONSTRUCTED
    root: Optional[MeasurementRoot] = None  # the study it holds within, if any
    note: str = ""


def P(note: str = "") -> Coef:
    return Coef(None, PENDING, None, note)


def C(v: float, note: str = "constructed demo value") -> Coef:
    return Coef(v, "CONSTRUCTED", None, note)


def _vals(*cs: Coef) -> Optional[List[float]]:
    if any(c is None or c.value is None for c in cs):
        return None
    return [c.value for c in cs]


@dataclass
class Hazard:
    """A loss event type k: rate lambda (per year) and the fraction of K it takes."""
    name: str
    rate: Coef                    # lambda_k(x)
    take: Coef                    # ell_k(x), fraction of K removed per event
    rebuild_mj: Coef              # E_rebuild per event
    scar_mj_per_yr: Coef          # lasting E_scar per year after an event, times rate


@dataclass
class Transfer:
    """Energy cost pushed from this agent onto `to` (a ledger name, or None = UNLOCATED)."""
    what: str
    mj_per_yr: Coef
    to: Optional[str]


@dataclass
class Protection:
    """Money spent to lower the agent's own hazard; the lowered hazard may land on others."""
    usd_per_yr: Coef
    hazard: str                   # which hazard it lowers
    delta_rate: Coef              # reduction in that hazard's rate for this agent
    shifted_to: Optional[str]     # where the hazard goes (ledger name) or None = UNLOCATED
    note: str = ""


@dataclass
class Agent:
    name: str
    position: Dict[str, str]      # declared position fields; no field is assumed causal
    a_mj_per_usd: Coef            # energy spent to earn one dollar
    b_mj_per_usd: Coef            # need-energy obtained per dollar spent
    mu: Coef                      # ordinary decay of K, per year
    hazards: List[Hazard] = field(default_factory=list)
    transfers: List[Transfer] = field(default_factory=list)
    protections: List[Protection] = field(default_factory=list)
    guard_mj_per_yr: Coef = field(default_factory=lambda: P("vigilance/avoidance energy: no instrument yet"))


# ---------------------------------------------------------------- per-agent quantities
def effective_rates(agents: List[Agent]) -> Dict[str, Dict[str, Optional[float]]]:
    """lambda after protection bought by anyone; shifted hazard lands on the named agent or UNLOCATED."""
    out: Dict[str, Dict[str, Optional[float]]] = {
        a.name: {h.name: h.rate.value for h in a.hazards} for a in agents}
    out[UNLOCATED] = {}
    for a in agents:
        for p in a.protections:
            d = p.delta_rate.value
            if d is None:
                out[a.name][p.hazard] = None
                continue
            if out[a.name].get(p.hazard) is not None:
                out[a.name][p.hazard] = max(0.0, out[a.name][p.hazard] - d)
            dest = p.shifted_to if p.shifted_to in out else UNLOCATED
            cur = out[dest].get(p.hazard, 0.0)
            out[dest][p.hazard] = None if cur is None else cur + d
    return out


def half_life_yr(a: Agent, rates: Optional[Dict[str, Optional[float]]] = None) -> Optional[float]:
    """tau_1/2 = ln 2 / (mu + sum lambda_k * ell_k); None if any input is PENDING."""
    rates = rates or {h.name: h.rate.value for h in a.hazards}
    if a.mu.value is None:
        return None
    total = a.mu.value
    for h in a.hazards:
        lam, ell = rates.get(h.name), h.take.value
        if lam is None or ell is None:
            return None
        total += lam * ell
    return math.log(2) / total if total > 0 else math.inf


def loss_energy_rate(a: Agent, K_mj: float, rates: Optional[Dict[str, Optional[float]]] = None) -> Optional[float]:
    """sum_k lambda_k (ell_k K + E_rebuild + E_scar) + E_guard, MJ per year; None if anything PENDING."""
    rates = rates or {h.name: h.rate.value for h in a.hazards}
    total = 0.0
    for h in a.hazards:
        v = _vals(h.take, h.rebuild_mj, h.scar_mj_per_yr)
        lam = rates.get(h.name)
        if v is None or lam is None:
            return None
        ell, reb, scar = v
        total += lam * (ell * K_mj + reb + scar)
    if a.guard_mj_per_yr.value is None:
        return None
    return total + a.guard_mj_per_yr.value


def kappa(a: Agent) -> Dict[str, Optional[float]]:
    """Private rate (energy the agent receives per dollar) vs full rate (plus what it pushes onto others).

    Full rate per dollar spent = b + externalized MJ per dollar spent.
    Externalization ratio X = externalized / (received + externalized).
    Converting MJ/yr transfers to per-dollar needs the agent's spend per year,
    read from SPEND; missing spend gives None."""
    b = a.b_mj_per_usd.value
    spend = spend_usd_per_yr(a)
    ext_vals = [t.mj_per_yr.value for t in a.transfers]
    if b is None or spend is None or any(v is None for v in ext_vals):
        return {"private": b, "full": None, "externalization_ratio": None, "rho": _rho(a)}
    ext_per_usd = sum(ext_vals) / spend if spend else 0.0
    full = b + ext_per_usd
    return {"private": b, "full": full,
            "externalization_ratio": ext_per_usd / full if full else None, "rho": _rho(a)}


SPEND: Dict[str, Coef] = {}   # agent name -> dollars spent per year (set by caller or demo)


def spend_usd_per_yr(a: Agent) -> Optional[float]:
    c = SPEND.get(a.name)
    return None if c is None else c.value


def _rho(a: Agent) -> Optional[float]:
    v = _vals(a.a_mj_per_usd, a.b_mj_per_usd)
    return None if v is None or v[0] == 0 else v[1] / v[0]


# ---------------------------------------------------------------- ledger-wide checks
def conservation(agents: List[Agent]) -> dict:
    """Every externalized MJ lands on a named agent or on UNLOCATED. Nothing is dropped."""
    names = {a.name for a in agents}
    landed: Dict[str, Optional[float]] = {n: 0.0 for n in names}
    landed[UNLOCATED] = 0.0
    out_total, pending = 0.0, []
    for a in agents:
        for t in a.transfers:
            dest = t.to if t.to in names else UNLOCATED
            if t.mj_per_yr.value is None:
                pending.append(f"{a.name}:{t.what}")
                landed[dest] = None
                continue
            out_total += t.mj_per_yr.value
            if landed[dest] is not None:
                landed[dest] += t.mj_per_yr.value
    known_in = sum(v for v in landed.values() if v is not None)
    return {"out_total": out_total, "landed": landed, "pending": pending,
            "balanced": not pending and abs(out_total - known_in) < 1e-9,
            "unlocated_share": (landed[UNLOCATED] / out_total) if out_total and landed[UNLOCATED] is not None else None}


def gradient_check(agents: List[Agent], national_kappa: Coef, tol: float = 1e-9) -> dict:
    """A single national money->energy rate is the claim grad_x kappa = 0. Check it against the agents."""
    flags = []
    privs = [(a.name, a.b_mj_per_usd.value) for a in agents]
    if national_kappa.value is None:
        flags.append("NATIONAL_RATE_PENDING")
    if any(v is None for _, v in privs):
        flags.append("AGENT_RATE_PENDING:" + ",".join(n for n, v in privs if v is None))
    known = [v for _, v in privs if v is not None]
    if len(known) >= 2 and max(known) - min(known) > tol:
        flags.append("NONZERO_GRADIENT: a single national rate is an undeclared transfer for these positions")
    if national_kappa.value is not None and known:
        off = [n for n, v in privs if v is not None and abs(v - national_kappa.value) > tol]
        if off:
            flags.append("NATIONAL_RATE_OFF_FOR:" + ",".join(off))
    return {"flags": flags, "single_rate_ok": not flags}


def step(agents: List[Agent], state: Dict[str, Dict[str, float]], dt: float,
         invest_mj_per_yr: Dict[str, float]) -> Dict[str, Dict[str, Optional[float]]]:
    """One Euler step of dK/dt = I - mu K - sum lambda ell K, and the energy loss ledger.

    state[name] = {"K": MJ}. Externalized transfers add to the bearer's
    `borne` total (or UNLOCATED). Returns a new state; None where an input is PENDING."""
    rates = effective_rates(agents)
    new: Dict[str, Dict[str, Optional[float]]] = {n: dict(v) for n, v in state.items()}
    new.setdefault(UNLOCATED, {"borne": 0.0})
    for a in agents:
        K = state[a.name]["K"]
        r = rates[a.name]
        if a.mu.value is None or any(r.get(h.name) is None or h.take.value is None for h in a.hazards):
            new[a.name]["K"] = None
            continue
        loss = sum(r[h.name] * h.take.value for h in a.hazards)
        new[a.name]["K"] = K + dt * (invest_mj_per_yr.get(a.name, 0.0) - a.mu.value * K - loss * K)
        for t in a.transfers:
            dest = t.to if t.to in state else UNLOCATED
            cur = new[dest].get("borne", 0.0)
            new[dest]["borne"] = None if (cur is None or t.mj_per_yr.value is None) else cur + dt * t.mj_per_yr.value
    return new


# ---------------------------------------------------------------- measurement roots found 2026-11-29
# Carried from the sources named; read at search-snippet / abstract depth unless stated.
ROOTS = {
    "bjs_imprisonment_2023": MeasurementRoot(
        "sentenced imprisonment rate per 100,000 adults (>1 yr)", "National Prisoner Statistics",
        {"place": "US", "window": "yearend 2023", "population": "adults by race/Hispanic origin"},
        {"coverage": "state + federal jurisdiction"}, "BJS", "https://bjs.ojp.gov/document/p23st.pdf",
        read_depth="VERBATIM", quote="p.13 (two-column PDF, sentence split across columns): 'In 2023, black adults (1,218 per 100,000) were' ... '5 times that of white adults (231 per'; audit C01-C02"),
    "pager_milwaukee": MeasurementRoot(
        "callback penalty for a criminal record", "paired-tester audit",
        # 2026-11-29 correction (dated note, docs/position_gradient_v0.1.md 4b): was
        # place "Milwaukee" and design "race varied, record held fixed". The linked
        # study is Pager, Western & Sugie, New York City 2004: race differs between
        # teams; the record is rotated within each matched pair.
        {"place": "New York City", "window": "2004", "step": "hiring callback or offer",
         "population": "men 22-26, 250 entry-level jobs from formal listings"},
        {"design": "two-person teams, same race within team; record rotated within pair"},
        "Pager, Western & Sugie",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/", read_depth="VERBATIM", quote="'the magnitude of the criminal record penalty suffered by black applicants (60 percent) is roughly double the size of the penalty for whites with a record (30 percent)'; '250 real entry-level jobs throughout New York City over nine months in 2004'; audit C04-C07"),
    "chetty_q1_q5": MeasurementRoot(
        "P(child top income quintile | parents bottom quintile)", "administrative tax records",
        {"place": "US", "cohort": "1980-82", "age": "~30", "income": "family"},
        # 2026-11-29 correction: was {"n": ">40 million children"}. The 1980-82 core
        # sample is 9,867,736 children; about 44 million is the 1980-91 extended sample.
        {"n": "9,867,736 children (core sample)"}, "Chetty et al. 2014", "https://www.nber.org/system/files/working_papers/w19843/w19843.pdf",
        read_depth="VERBATIM", quote="'This probability is 7.5% in the U.S.'; Table I 'Number of observations 9,867,736'; audit C15, C19, C35"),
    "ajca_lobbying": MeasurementRoot(
        # 2026-11-29 correction: instrument was "audited corporate tax disclosures".
        # It is 10-K text search plus Senate lobbying disclosures (spend estimated as a maximum).
        # 2026-11-29 later dated note (read-depth audit C27): the correction above was not
        # needed. The authors' abstract says "we use audited corporate tax disclosures"; those
        # disclosures are in 10-K financial statements. Both descriptions hold; both kept.
        "tax savings per lobbying dollar",
        "audited corporate tax disclosures (10-K) + Senate lobbying filings",
        {"place": "US", "provision": "AJCA 2004 repatriation holiday", "population": "93 lobbying firms"},
        {"lobbying_usd": 282.7e6, "savings_usd": 62.5e9},
        # 2026-11-29 dated note (read-depth audit E1): was "Alexander, Mazza & Scholz";
        # the paper lists the authors as Alexander, Scholz, Mazza.
        "Alexander, Scholz & Mazza",
        "http://www.kropfpolisci.com/rates.of.return.for.corps.from.lobbying.pdf",
        read_depth="VERBATIM", quote="abstract: 'we use audited corporate tax disclosures ... a return in excess of $220 for every $1 spent on lobbying'; 'the lobbying group spent $282.7 million ... and received $62.5 billion in tax savings'; audit C23-C27"),
}


def denominator_fixtures() -> Dict[str, Denominator]:
    """F6: incarceration loss on three denominators. F7: two Q1->Q5 mobility figures."""
    def loss(measurand, source, quote):
        return Denominator(measurand, [Chain(measurand, "loss", [], MeasurementRoot(
            measurand, "earnings study", {"population": "formerly imprisoned"}, {}, "authors", source,
            read_depth="VERBATIM", quote=quote))])
    f6_usd = loss("lifetime earnings lost, USD", "Brennan Center 2020", "'Formerly imprisoned Black and Latino people suffer greater lifetime earnings losses \u2014 $358,900 and $511,500, respectively \u2014 than their white counterparts, whose losses amount to $267,000'; audit C08-C10")
    f6_pct = loss("percent of own expected lifetime earnings lost", "Richmond Fed WP 21-11", "abstract: 'First-time incarceration reduces expected lifetime earnings by 39% (59%) ... for black (white) men with a high school degree'; audit C11-C12")
    q = lambda cohort, age, note, quote: Denominator("P(Q1->Q5)", [Chain("Q1->Q5", "probability", [], MeasurementRoot(
        "P(child top quintile | parents bottom quintile)", "tax records",
        {"cohort": cohort, "age": age}, {}, "Chetty et al.", note, read_depth="VERBATIM", quote=quote))])
    f7_a = q("1980-82", "~30", "QJE 2014: 7.5%", "'This probability is 7.5% in the U.S.'; Table I 'Number of observations 9,867,736'; audit C15, C19, C35")
    f7_b = q("1986", "26", "AER P&P 2014: 9.0%", "'the probability of reaching the top quintile conditional on coming from the bottom quintile of parental income is 8.4% in 1971 and 9% in 1986'; 'Children's incomes are measured at age 26'; audit C20-C22")
    return {"F6_usd": f6_usd, "F6_pct": f6_pct, "F7_a": f7_a, "F7_b": f7_b}


# ---------------------------------------------------------------- constructed demo
def demo() -> List[Agent]:
    """Three CONSTRUCTED agents. The numbers show how the terms combine; they are not findings."""
    SPEND.clear()
    SPEND.update({"born_low": C(25_000), "born_mid": C(60_000), "born_high": C(400_000)})
    jail = lambda lam, ell: Hazard("incarceration", C(lam), C(ell), C(20_000), C(5_000))
    low = Agent("born_low", {"birth": "bottom quintile"}, C(4.0), C(2.0), C(0.05), [jail(0.02, 0.6)],
                guard_mj_per_yr=C(2_000))
    mid = Agent("born_mid", {"birth": "middle quintile"}, C(3.0), C(2.5), C(0.05), [jail(0.005, 0.5)],
                guard_mj_per_yr=C(500))
    high = Agent("born_high", {"birth": "top quintile"}, C(1.0), C(3.0), C(0.05), [jail(0.002, 0.2)],
                 transfers=[Transfer("pollution borne downwind", C(300_000), "born_low"),
                            Transfer("supply-chain labor load", C(200_000), None)],
                 protections=[Protection(C(50_000), "incarceration", C(0.001), "born_low",
                                         note="constructed: protection bought, hazard shifted")],
                 guard_mj_per_yr=C(100))
    return [low, mid, high]


def report() -> str:
    agents = demo()
    rates = effective_rates(agents)
    out = ["CONSTRUCTED demo -- shows how terms combine; no number here is a finding."]
    for a in agents:
        k = kappa(a)
        hl0, hl1 = half_life_yr(a), half_life_yr(a, rates[a.name])
        out.append(f"  {a.name:<10} rho={k['rho']:.2f}  kappa_private={k['private']}  kappa_full={k['full']:.2f}"
                   f"  X={k['externalization_ratio']:.2f}  half-life {hl0:.1f} -> {hl1:.1f} yr after protection")
    c = conservation(agents)
    out.append(f"  externalized {c['out_total']:,.0f} MJ/yr; landed {c['landed']}; unlocated share {c['unlocated_share']:.2f}")
    out.append(f"  hazard shifted to UNLOCATED: {rates[UNLOCATED]}")
    g = gradient_check(agents, C(2.5, "a single national rate"))
    out.append(f"  single national rate: {g['flags']}")
    F = denominator_fixtures()
    for x, y in (("F6_usd", "F6_pct"), ("F7_a", "F7_b")):
        r = compare(F[x], F[y])
        out.append(f"  [{x} vs {y}] {r['verdict']}: {r['reasons']}")
    return "\n".join(out)


# ---------------------------------------------------------------- selftest
def selftest() -> bool:
    agents = demo()
    low, mid, high = agents
    rates = effective_rates(agents)
    hl = half_life_yr(low)
    a_pending = Agent("p", {}, C(1), C(1), C(0.05), [Hazard("x", P(), C(0.5), C(1), C(1))])
    a_zero_ext = Agent("z", {}, C(1), C(2), C(0.05))
    SPEND["z"] = C(1000)
    c = conservation(agents)
    st = step(agents, {"born_low": {"K": 100_000}, "born_mid": {"K": 100_000}, "born_high": {"K": 100_000}},
              1.0, {"born_low": 5_000, "born_mid": 5_000, "born_high": 5_000})
    F = denominator_fixtures()
    checks = [
        ("half-life formula", abs(hl - math.log(2) / (0.05 + 0.02 * 0.6)) < 1e-12),
        ("PENDING hazard -> half-life None", half_life_yr(a_pending) is None),
        ("PENDING hazard -> loss rate None", loss_energy_rate(a_pending, 1000) is None),
        ("PENDING guard -> loss rate None", loss_energy_rate(Agent("g", {}, C(1), C(1), C(0.1)), 10) is None),
        ("higher hazard, shorter half-life", half_life_yr(low) < half_life_yr(mid) < half_life_yr(high)),
        ("protection lowers own rate", abs(rates["born_high"]["incarceration"] - 0.001) < 1e-12),
        ("protection shifts rate to named agent", abs(rates["born_low"]["incarceration"] - 0.021) < 1e-12),
        ("shifted to None lands UNLOCATED", effective_rates([Agent("q", {}, C(1), C(1), C(0.1),
            [Hazard("h", C(0.01), C(0.1), C(1), C(1))], protections=[Protection(C(1), "h", C(0.004), None)])]
            )[UNLOCATED] == {"h": 0.004}),
        ("externalized conserved", c["balanced"] and abs(c["out_total"] - 500_000) < 1e-9),
        ("unnamed bearer -> UNLOCATED", abs(c["landed"][UNLOCATED] - 200_000) < 1e-9),
        ("kappa_full >= private when externalizing", kappa(high)["full"] > kappa(high)["private"]),
        ("no externalization -> full == private", kappa(a_zero_ext)["full"] == kappa(a_zero_ext)["private"]),
        ("PENDING transfer -> full None", kappa(Agent("t", {}, C(1), C(1), C(0.1),
            transfers=[Transfer("x", P(), "a")])) ["full"] is None),
        ("single rate flagged on gradient", any(f.startswith("NONZERO_GRADIENT")
                                                 for f in gradient_check(agents, C(2.5))["flags"])),
        ("single rate ok on measured zero gradient", gradient_check(
            [Agent("u", {}, C(1), C(2), C(0.1)), Agent("v", {}, C(1), C(2), C(0.1))], C(2.0))["single_rate_ok"]),
        ("national rate PENDING flagged", "NATIONAL_RATE_PENDING" in gradient_check(agents, P())["flags"]),
        ("step: borne lands on bearer", abs(st["born_low"]["borne"] - 300_000) < 1e-9
         and abs(st[UNLOCATED]["borne"] - 200_000) < 1e-9),
        ("step: PENDING -> K None", step([a_pending], {"p": {"K": 1.0}}, 1.0, {})["p"]["K"] is None),
        ("F6 USD vs percent not commensurable", compare(F["F6_usd"], F["F6_pct"])["verdict"] == "NOT_COMMENSURABLE"),
        ("F7 cohorts not commensurable", compare(F["F7_a"], F["F7_b"])["verdict"] == "NOT_COMMENSURABLE"),
    ]
    bad = [n for n, ok in checks if not ok]
    print("position_gradient selftest %d/%d" % (len(checks) - len(bad), len(checks)))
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
