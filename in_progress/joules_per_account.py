"""
joules_per_account.py  (PROPOSED, v0.1)

written by: Claude (claude-opus-5-5, self-report) · co-authored · 2026-12-13 · CC0 · stdlib only
origin: owner, voice 2026-12-13 18:39-18:44 EST: "Start with the joules ... whether it's an account of $5 or
an account of $5 million, it takes approximately the same. What are the joules there? Let's start doing the math."
companion: in_progress/dcea_money_layer.py (T3-T7), docs/DCEA_wellhead_case_v0.1.md §13

Bottom-up: the physical work one financial account causes per year, component by component, in joules.
The balance amount does not appear anywhere: a $5 record and a $5 million record are the same bytes.
Human time is shown two ways and kept apart:
  metabolic  the body's own power while doing the task (~100 W resting-plus-desk work)
  supported  the economy's energy behind one hour of that person (food, housing, transport, office, devices),
             via cost x MJ per dollar (DCEA R13); this is the larger and softer number
Every input: (tag, low, high). PENDING stays None and is listed, never zero (DCEA R11).
"""

J_PER_KWH = 3.6e6

# ---- physical anchors ---------------------------------------------------------------------------------
STORAGE_KWH_PER_TB_YR = ("SRC-RECALL: replicated online storage incl. facility overhead, order 5-20 kWh/TB-yr", 5.0, 20.0)
TRANSFER_KWH_PER_GB = ("SRC-RECALL: Aslan et al. 2018 ~0.06 kWh/GB (2015 data, falling ~half every 2 yr); newer ~0.005", 0.005, 0.06)
SERVER_W = ("SRC-RECALL: one loaded server incl. cooling share ~300-600 W", 300.0, 600.0)
BODY_W = ("SRC-RECALL: human metabolic rate at desk work ~100-120 W", 100.0, 120.0)
MJ_PER_USD = ("SRC-RECALL: US primary energy / GDP ~4 MJ per dollar (order); date-stamp per R13", 4.0, 4.0)
HOUR_COST_USD = ("SRC-RECALL: fully loaded admin/compliance hour ~$40-80", 40.0, 80.0)

# ---- one account, per year --------------------------------------------------------------------------
# machine components: (tag, low, high, unit)
ACCOUNT = {
    "record size (bytes)":                ("PROPOSED: master record + history rows", 5e4, 5e6),
    "replicas incl. backups":             ("PROPOSED", 3, 8),
    "log bytes written per year":         ("PROPOSED: every read/write logged", 1e5, 1e8),
    "batch server-seconds per year":      ("PROPOSED: nightly accrual, risk, reconciliation, 365 runs", 365 * 0.01, 365 * 1.0),
    "statements + reports (MB/yr out)":   ("PROPOSED: statements, regulatory extracts, auditor pulls", 1.0, 200.0),
    "security ops server-seconds per yr": ("PROPOSED: encryption, key rotation, SIEM scans, integrity checks", 10.0, 3600.0),
}
HUMAN = {
    "human minutes per year":             ("PROPOSED: reviews, KYC refresh, disputes, audit sampling, compliance", 1.0, 120.0),
}
RETENTION = {
    # record class: (tag, years kept after the account closes)
    "tax records":                        ("SRC-RECALL: mostly 3-7 yr", 3, 7),
    "entity formation / ownership":       ("SRC-RECALL: life of entity + years after", 7, 30),
    # was 20-50 yr (SRC-RECALL). Owner OBSERVED 2026-12-13: wells ~100 yr old still monitored; a stated 50 yr end
    # did not hold where a past release reached water (case K1, wellhead doc §15.9-§15.10). No end date.
    "well / environmental records":       ("OWNER OBSERVED: wells ~100 yr old still monitored; ends when the water says so", None, None),
    "litigation hold / counsel practice": ("OWNER + SRC-RECALL: 'keep it forever' in practice; open-ended", 30, None),
}


def per_account_year(i):
    g = lambda k: ACCOUNT[k][i]
    stored_tb = (g("record size (bytes)") * g("replicas incl. backups") + g("log bytes written per year")) / 1e12
    storage_j = stored_tb * STORAGE_KWH_PER_TB_YR[i] * J_PER_KWH
    batch_j = g("batch server-seconds per year") * SERVER_W[i]
    out_j = g("statements + reports (MB/yr out)") / 1e3 * TRANSFER_KWH_PER_GB[i] * J_PER_KWH
    sec_j = g("security ops server-seconds per yr") * SERVER_W[i]
    machine = storage_j + batch_j + out_j + sec_j
    minutes = HUMAN["human minutes per year"][i]
    metabolic_j = minutes * 60 * BODY_W[i]
    supported_j = minutes / 60 * HOUR_COST_USD[i] * MJ_PER_USD[i] * 1e6
    return dict(storage_J=storage_j, batch_J=batch_j, transfer_J=out_j, security_J=sec_j,
                machine_J=machine, metabolic_J=metabolic_j, supported_J=supported_j)


# ---- the chain: accounts around one well (owner, voice 2026-12-13 18:50 EST: "Yes, please") ------------
# (tag, low, high, retention class). Counts are accounts that exist because this well exists, or the
# well's share of shared ones. Each is kept active for the well's life, then by its retention class.
CHAIN = {
    "royalty / mineral owner accounts":  ("PROPOSED: owners 20-500", 20, 500, "well / environmental records"),
    "working-interest partner accounts": ("PROPOSED", 2, 30, "entity formation / ownership"),
    "vendor / contractor accounts":      ("PROPOSED: rig, sand, rail, trucks, water, pumps, crews, suppliers", 30, 200, "tax records"),
    "payroll accounts (well's share)":   ("PROPOSED: workers whose pay is charged to this well", 20, 300, "tax records"),
    "loan / credit facility (share)":    ("PROPOSED", 1, 10, "entity formation / ownership"),
    "hedge / derivative positions":      ("PROPOSED: well's share of portfolio hedges", 1, 20, "tax records"),
    "insurance policies (share)":        ("PROPOSED", 2, 15, "litigation hold / counsel practice"),
    "entity bank + ledger accounts":     ("PROPOSED: each LLC in the chain, well's share (see T7)", 1, 60, "entity formation / ownership"),
    "regulatory / permit filings":       ("PROPOSED: state, federal, environmental registrations", 5, 40, "well / environmental records"),
    "tax registrations / returns":       ("PROPOSED: severance, income, property, sales/use", 4, 30, "tax records"),
}
WELL_LIFE = (None, 10, 20)
ENERGY_IN_MJ = (None, 152_500_000, 2_440_000_000)   # from dcea_money_layer.py (EROI-sized), low / high
# open-ended classes have no end; the run needs a horizon. Was 50 (Claude placeholder, shorter than observed).
# Now 100 = the oldest wells the owner has seen still monitored: a FLOOR on the tail, not an end. FLAGGED.
OPEN_ENDED_CAP_YEARS = 100
HORIZON_SWEEP = (50, 100, 150)                       # shows how much the answer depends on the cap

# post-closure safety rounds: per WELL, not per account (owner OBSERVED: manual checks, tanks, sulfur, salt
# water and oil contained, on capped / shut-in / dry / never-run wells; wellhead doc §15.9-§15.10)
SAFETY_ROUND = {
    "visits per year":         ("PROPOSED: TX asks an annual test of inactive wells >25 yr (RRC H-15); more where water", 1, 12),
    "hours per visit incl drive": ("PROPOSED", 2.0, 8.0),
    "round trip km":           ("PROPOSED: rural lease roads", 40.0, 300.0),
    "fuel L per km":           ("SRC-RECALL: pickup ~0.12, water truck ~0.35", 0.12, 0.35),
    "water hauled m3 per year": ("PROPOSED: 0 where dry; owner OBSERVED hauling off plugged wells", 0.0, 200.0),
}
DIESEL_MJ_PER_L = 38.6                               # SRC-RECALL
HAUL_MJ_PER_M3 = (None, 50.0, 300.0)                 # PROPOSED: truck fuel per m3 hauled, by distance


def chain_total(i):
    a = per_account_year(i)
    rows, machine, allin = [], 0.0, 0.0
    for name, (tag, lo, hi, rclass) in CHAIN.items():
        n = (lo, hi)[i - 1]
        _, rlo, rhi = RETENTION[rclass]
        r = (rlo, rhi)[i - 1]
        capped = r is None
        r = OPEN_ENDED_CAP_YEARS if capped else r
        years = WELL_LIFE[i] + r
        m = n * a["machine_J"] * years
        # people stop touching most ACCOUNT records after closure (human cost over active life only);
        # the people who keep going out to the WELL are counted once, per well, in safety_tail()
        h = n * a["supported_J"] * WELL_LIFE[i]
        rows.append((name, n, years, capped, m, h))
        machine += m; allin += m + h
    return rows, machine, allin


def safety_tail(i, horizon=None):
    """Per well, from shut-in to the horizon. Fuel + hauling + people (metabolic and supported)."""
    horizon = OPEN_ENDED_CAP_YEARS if horizon is None else horizon
    g = lambda k: SAFETY_ROUND[k][i]
    visits = g("visits per year")
    fuel_j = visits * g("round trip km") * g("fuel L per km") * DIESEL_MJ_PER_L * 1e6
    haul_j = g("water hauled m3 per year") * HAUL_MJ_PER_M3[i] * 1e6
    hours = visits * g("hours per visit incl drive")
    metabolic_j = hours * 3600 * BODY_W[i]
    supported_j = hours * HOUR_COST_USD[i] * MJ_PER_USD[i] * 1e6
    per_year = fuel_j + haul_j + supported_j
    return dict(per_year_J=per_year, fuel_J=fuel_j, haul_J=haul_j, hours=hours,
                metabolic_J=metabolic_j, supported_J=supported_j, years=horizon,
                total_J=per_year * horizon)


def fmt(j):
    for unit, f in (("GJ", 1e9), ("MJ", 1e6), ("kJ", 1e3)):
        if abs(j) >= f:
            return f"{j / f:,.2f} {unit}"
    return f"{j:,.1f} J"


def report():
    L = ["JOULES PER ACCOUNT PER YEAR (the balance amount never enters: $5 and $5M cost the same)", ""]
    for i, case in ((1, "low"), (2, "high")):
        r = per_account_year(i)
        L += [f"[{case}]",
              f"  storage (record x replicas + logs)   {fmt(r['storage_J']):>12}",
              f"  nightly batch compute                {fmt(r['batch_J']):>12}",
              f"  statements, reports out              {fmt(r['transfer_J']):>12}",
              f"  security operations                  {fmt(r['security_J']):>12}",
              f"  MACHINE total                        {fmt(r['machine_J']):>12}",
              f"  human, metabolic (body only)         {fmt(r['metabolic_J']):>12}",
              f"  human, supported (economy behind it) {fmt(r['supported_J']):>12}", ""]
    L += ["BREAK-EVEN: the balance's own energy equivalent (R13) vs one year of keeping it"]
    for bal in (5, 5_000, 5_000_000):
        eq = bal * MJ_PER_USD[1] * 1e6
        lo = per_account_year(1); hi = per_account_year(2)
        L.append(f"  ${bal:>9,}  ≈ {fmt(eq):>10}   one year kept: machine {fmt(lo['machine_J'])}-{fmt(hi['machine_J'])},"
                 f" all-in {fmt(lo['machine_J'] + lo['supported_J'])}-{fmt(hi['machine_J'] + hi['supported_J'])}")
    L += ["  (a small balance can cost more energy to keep for a year than it stands for)", ""]
    L += ["THE CHAIN AROUND ONE WELL (accounts x per-account-year x (well life + retention))"]
    for i, case in ((1, "low"), (2, "high")):
        rows, machine, allin = chain_total(i)
        n_total = sum(r[1] for r in rows)
        L.append(f"  [{case}] {n_total:,} accounts")
        for name, n, years, capped, m, h in rows:
            flag = " (open-ended, capped)" if capped else ""
            L.append(f"    {name:<36} {n:>5} x {years:>3} yr{flag:<22} machine {fmt(m):>10} · people {fmt(h):>10}")
        L.append(f"    TOTAL machine {fmt(machine)} · all-in {fmt(allin)}"
                 f" · all-in / energy in {allin / (ENERGY_IN_MJ[i] * 1e6):.3%}")
    L += [""]
    L += ["POST-CLOSURE SAFETY ROUNDS, per well (owner OBSERVED; no end date: horizon is a floor, FLAGGED)"]
    for i, case in ((1, "low"), (2, "high")):
        t = safety_tail(i)
        L.append(f"  [{case}] {t['hours']:.0f} h/yr · fuel {fmt(t['fuel_J'])}/yr · hauling {fmt(t['haul_J'])}/yr"
                 f" · people (supported) {fmt(t['supported_J'])}/yr -> {fmt(t['total_J'])} over {t['years']} yr"
                 f" = {t['total_J'] / (ENERGY_IN_MJ[i] * 1e6):.3%} of energy in")
    L += ["  a never-run or dry well carries this with zero output: net negative from day one", ""]
    L += ["HORIZON SWEEP (open-ended classes + safety tail; the cap is a choice, not a finding)"]
    for i, case in ((1, "low"), (2, "high")):
        cells = []
        for hz in HORIZON_SWEEP:
            global OPEN_ENDED_CAP_YEARS
            keep = OPEN_ENDED_CAP_YEARS; OPEN_ENDED_CAP_YEARS = hz
            _, _, allin = chain_total(i); allin += safety_tail(i, hz)["total_J"]
            OPEN_ENDED_CAP_YEARS = keep
            cells.append(f"{hz} yr {allin / (ENERGY_IN_MJ[i] * 1e6):.3%}")
        L.append(f"  [{case}] " + " · ".join(cells))
    L += [""]
    L += ["RETENTION after the account closes (each class keeps the machine part running):"]
    for k, (tag, lo, hi) in RETENTION.items():
        span = "open-ended" if lo is None else f"{lo}-{hi if hi else 'open-ended'}"
        L.append(f"  {k:<36} {span} yr   [{tag}]")
    L += ["", "PENDING: hardware embodied energy per stored TB; the cooling water per kWh; the network",
          "  backbone share; the regulator's own systems that receive the reports."]
    return "\n".join(L)


if __name__ == "__main__":
    print(report())
