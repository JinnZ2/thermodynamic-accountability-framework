"""
dcea_money_layer.py  (PROPOSED, v0.1)

written by: Claude (claude-opus-5-5, self-report) · co-authored · 2026-12-13 · CC0 · stdlib only
origin: owner, voice 2026-12-13 18:16-18:22 EST: count the money layer behind one well -- how many
hands the money passes through, and what each hop costs in energy -- "even if it's cents".
companion: docs/DCEA_wellhead_case_v0.1.md, docs/DCEA_money_layer_v0.1.md

What it does
  counts transactions per well by class (low / high case), then prices each one three ways:
    T1 processing only     electricity to move the record     (TIPS-class system)
    T2 payment system      issuer-level energy per transaction (card network, incl. its overhead)
    T3 fully loaded        staff, offices, audit, software per transaction, via cost -> MJ (DCEA R8 + R13)
  and compares the total to the well's own energy output.

Every input carries a tag. PENDING inputs are None and are reported, never counted as 0 (DCEA R11).
"""

KWH_MJ = 3.6

# ---- energy per transaction (tag, value) -----------------------------------------------
E_PER_TXN_KWH = {
    "T1_processing": ("SOURCED IMF FTN 2022/006: TIPS ~4e-5 kWh/txn", 4e-5),
    "T2_payment_system": ("SOURCED IMF FTN 2022/006: card issuer 2019 ~0.04 kWh/txn", 0.04),
}
# T3 fully loaded = back-office cost per transaction x energy per dollar (DCEA R13 money->MJ)
COST_PER_TXN_USD = ("SRC-RECALL: accounts-payable benchmarks ~$5 (best) to ~$15 (median) per invoice; page not opened", (5.0, 15.0))
MJ_PER_USD = ("SRC-RECALL: US primary energy / GDP ~4 MJ per dollar (order of magnitude); date-stamp needed per R13", 4.0)

# ---- transactions per well (tag, low, high) --------------------------------------------
# counted to first barrel (setup) and per year after (operating); ranges are PROPOSED until sourced
TXN_SETUP = {
    "equity + fund flows":      ("PROPOSED", 50, 500),
    "loans, bonds, covenants":  ("PROPOSED", 20, 200),
    "leases, title, bonuses":   ("PROPOSED", 20, 400),     # horizontal wells cross many tracts
    "permits, fees, bonds":     ("PROPOSED", 10, 60),
    "contractor invoices":      ("PROPOSED", 300, 4000),   # rig, sand, rail, trucks, water, pumps, crews
    "contractor payments":      ("PROPOSED", 300, 4000),   # each invoice paid and cleared
    "payroll lines":            ("PROPOSED", 200, 2000),   # worker x pay period, across all crews
    "insurance + tax filings":  ("PROPOSED", 20, 200),
}
TXN_PER_YEAR = {
    "royalty payments":         ("PROPOSED: owners 20-500 x 12 months", 240, 6000),
    "crude sales + settlement": ("PROPOSED", 12, 120),
    "hedges + monthly rolls":   ("PROPOSED", 12, 200),
    "paper-barrel trades":      None,   # set below from the turnover ratio
    "operating invoices":       ("PROPOSED", 200, 2000),
}
PAPER_TURNOVER = ("SOURCED RBA Bulletin Sep 2012, Table 1: exchange crude turnover ~12x physical "
                  "production by value (2011); exchange only, OTC excluded -> floor", 12.0)
CONTRACT_BBL = 1000.0

# ---- the well (tag, low, high) --------------------------------------------------------
WELL_BBL_PER_YEAR = ("PROPOSED: horizontal well year-avg output, placeholder", 50_000.0, 200_000.0)
WELL_LIFE_YEARS = ("PROPOSED", 10, 20)
GJ_PER_BBL = ("SRC-RECALL: crude ~6.1 GJ/bbl", 6.1)
EROI_WELLHEAD = ("PROPOSED: wellhead-boundary EROI used only to size energy-in (low, high)", 20.0, 10.0)
CAPEX_USD = ("SRC-RECALL: horizontal Permian well ~$8-12M drilled and completed", 8e6, 12e6)
FINANCE_SHARE = ("PROPOSED: interest, fees, underwriting, hedging margin as share of capex", 0.10, 0.30)


# ---- T5 touch layer (owner, voice 2026-12-13 18:25-18:29 EST) ---------------------------------
# "how many times are people touching that number having that number have to be pulled up ...
#  and that's in each and every single aspect" / "every contractor ... their own attribution of that
#  to all of their employees" / "every time somebody wants to go against that loan or against that
#  balance ... interest or hedge against it ... or leverage it ... going in again on something of an
#  original. So you're not looking at just a few thousand."
# Structure: one ORIGINAL balance spawns derived claims (loan, hedge, insurance, leverage, securitization,
# contractor receivables); each claim is held on its own books by its own parties, each party keeps its
# own copy, reads it machine-side every day and human-side on logins, reports, audits, compliance.
# Derived claims can spawn further claims (depth). Touches multiply; they do not add.
TOUCH = {
    # (tag, low, high)
    "derived claims per original":   ("PROPOSED", 5, 15),     # loan, hedge, insurance, leverage, receivables...
    "derivation depth":              ("PROPOSED", 1, 2),      # claims on claims
    "wells per derived claim":       ("PROPOSED: hedges, credit lines, insurance cover portfolios", 200, 20),
    "parties per claim":             ("PROPOSED", 3, 6),      # holder, counterparty, bank, auditor, insurer, regulator
    "copies per party":              ("PROPOSED", 3, 6),      # primary, replicas, backups
    "machine reads per copy per day":("PROPOSED", 2, 50),     # batch risk, interest accrual, reconciliation
    "human touches per party per yr":("PROPOSED: most handling is machine-side; people pull at month-end, audit, dispute", 1, 6),
}
ORIGINALS_PER_WELL = ("PROPOSED: balances, loans, invoices, royalty and payroll accounts tied to one well", 50, 600)
E_MACHINE_READ_J = ("SRC-RECALL: a replicated database read incl. data-centre overhead ~1e-3 to 1 J; boundary disputed", 1e-3, 1.0)
E_HUMAN_TOUCH = ("PROPOSED: a person pulling and checking the number, ~5-15 min at back-office cost, x MJ/$", None, None)
HUMAN_MIN_COST_USD = ("SRC-RECALL: fully loaded back-office ~$1/min order of magnitude", 1.0)


def touch_layer(i):
    g = lambda k: TOUCH[k][i]
    claims = sum(g("derived claims per original") ** d for d in range(1, g("derivation depth") + 1))
    # originals sit with this well; derived claims are portfolio-level, so the well carries its share
    holdings = ORIGINALS_PER_WELL[i] * (1 + claims / g("wells per derived claim")) * g("parties per claim")
    machine = holdings * g("copies per party") * g("machine reads per copy per day") * 365
    human = holdings * g("human touches per party per yr")
    minutes = 5 if i == 1 else 10
    e_machine_mj = machine * E_MACHINE_READ_J[i] / 1e6
    e_human_mj = human * minutes * HUMAN_MIN_COST_USD[1] * MJ_PER_USD[1]
    fte = human * minutes / 60 / 1800          # ~1,800 working hours per full-time person per year
    return dict(holdings=holdings, machine_touches_yr=machine, human_touches_yr=human, fte=fte,
                machine_MJ_yr=e_machine_mj, human_MJ_yr=e_human_mj)


# ---- T6 record tail (owner, voice 2026-12-13 18:31-18:34 EST) ----------------------------------
# "the touches that have to be saved after the touch ... the audit of the touches ... all the way
#  backwards ... security ... any kind of cron job ... the maintenance of all of that"
# "that's future generations that are going to have to pay for that well."
# Every machine touch writes a log entry; entries are kept by rule for years, replicated, backed up,
# encrypted, re-read by security scans and audits; audits leave their own logs. The tail runs past
# the well's last barrel by the retention period.
TAIL = {
    "bytes per log entry":            ("PROPOSED", 200, 1000),
    "replicas incl. backups":         ("PROPOSED", 3, 6),
    "retention years":                ("SRC-RECALL: broker records 6 yr (some rules), bank practice ~7 yr; legal holds longer", 6, 10),
    "security re-reads per entry/yr": ("PROPOSED: SIEM scans, integrity checks", 1, 12),
    "audit-of-audit factor":          ("PROPOSED: audits log their own reads; adds a fraction on top", 1.05, 1.3),
}
KWH_PER_TB_YEAR = ("SRC-RECALL: replicated online storage incl. facility overhead, order 10 kWh per TB-year; boundary disputed", 5.0, 20.0)
HARDWARE_REFRESH = ("PENDING: embodied energy of servers and drives replaced every ~3-5 yr across the tail", None)


def record_tail(i):
    t = touch_layer(i)
    g = lambda k: TAIL[k][i]
    life = WELL_LIFE_YEARS[i]
    entries_yr = t["machine_touches_yr"] * g("audit-of-audit factor")
    tb_written_yr = entries_yr * g("bytes per log entry") * g("replicas incl. backups") / 1e12
    # each year's entries are held for the retention period: TB-years per year written
    tb_years = tb_written_yr * g("retention years") * life
    storage_mj = tb_years * KWH_PER_TB_YEAR[i] * KWH_MJ
    reread_mj = entries_yr * g("security re-reads per entry/yr") * g("retention years") * life * E_MACHINE_READ_J[i] / 1e6
    return dict(entries_yr=entries_yr, tb_written_yr=tb_written_yr, tail_years_after_last_barrel=g("retention years"),
                storage_MJ_life=storage_mj, reread_MJ_life=reread_mj)


# ---- T7 per-entity overhead (owner, voice 2026-12-13 18:36-18:39 EST) ---------------------------
# Owner: back-office hours cannot be read off the well's own books: shells, LLCs, contractors, off-book
# accountants and each shell's dedicated back-office suppliers never land there. "For every shell company
# they create, now you've just created another whole record system that has to be updated and kept ...
# audited, book kept ... and the records kept ad infinitum."
# Each legal entity carries a FIXED stack whatever it produces: registered agent, annual state filing, its
# own tax return, bank accounts, books, audit or review, record retention. Load scales with entity COUNT.
ENTITY = {
    "entities in the chain around a well": ("PROPOSED: operator subsidiaries + contractor shells + their dedicated suppliers", 10, 150),
    "wells each entity serves":            ("PROPOSED: an entity's overhead is shared across the wells it touches", 200, 20),
    "staff hours per entity per year":     ("PROPOSED: filings, tax, books, bank, review, retention", 40, 600),
    "years an entity persists after":      ("PROPOSED: dissolution lags; records kept after", 3, 10),
}
HOUR_COST_USD = ("SRC-RECALL: fully loaded admin/accounting hour ~$60 order of magnitude", 60.0)


def entity_overhead(i):
    g = lambda k: ENTITY[k][i]
    share = g("entities in the chain around a well") / g("wells each entity serves")
    hours_yr = share * g("staff hours per entity per year")
    years = WELL_LIFE_YEARS[i] + g("years an entity persists after")
    mj = hours_yr * years * HOUR_COST_USD[1] * MJ_PER_USD[1]
    return dict(entity_share=share, hours_yr=hours_yr, years=years, MJ_life=mj)


def _case(i):
    return "low" if i == 1 else "high"


def run():
    out = {}
    for i in (1, 2):                     # 1 = low, 2 = high
        bbl = WELL_BBL_PER_YEAR[i]
        life = WELL_LIFE_YEARS[i]
        paper = bbl * PAPER_TURNOVER[1] / CONTRACT_BBL
        setup = sum(v[i] for v in TXN_SETUP.values())
        yearly = sum(v[i] for k, v in TXN_PER_YEAR.items() if v) + paper
        total_txn = setup + yearly * life

        t1 = total_txn * E_PER_TXN_KWH["T1_processing"][1] * KWH_MJ
        t2 = total_txn * E_PER_TXN_KWH["T2_payment_system"][1] * KWH_MJ
        cost = COST_PER_TXN_USD[1][i - 1]
        t3 = total_txn * cost * MJ_PER_USD[1]
        out_mj = bbl * life * GJ_PER_BBL[1] * 1000.0
        in_mj = out_mj / EROI_WELLHEAD[i]
        t4 = CAPEX_USD[i] * FINANCE_SHARE[i] * MJ_PER_USD[1]
        out[_case(i)] = dict(setup_txn=setup, txn_per_year=round(yearly), paper_trades_per_year=round(paper),
                             life_txn=round(total_txn), money_usd=round(total_txn * cost),
                             T1_MJ=t1, T2_MJ=t2, T3_MJ=t3, well_out_MJ=out_mj,
                             T3_share_of_output=t3 / out_mj, energy_in_MJ=in_mj, T4_MJ=t4,
                             T3T4_share_of_energy_in=(t3 + t4) / in_mj)
    return out


def report():
    r = run()
    L = ["DCEA money layer, one well (PROPOSED inputs; see tags in source)", ""]
    for case, d in r.items():
        L += [f"[{case}]",
              f"  transactions to first barrel   {d['setup_txn']:>10,}",
              f"  transactions per year          {d['txn_per_year']:>10,}   (paper-barrel trades {d['paper_trades_per_year']:,})",
              f"  transactions over well life    {d['life_txn']:>10,}",
              f"  back-office cost, life         ${d['money_usd']:>10,}",
              f"  T1 processing only             {d['T1_MJ']:>14,.1f} MJ",
              f"  T2 payment-system level        {d['T2_MJ']:>14,.0f} MJ",
              f"  T3 fully loaded (R8 + R13)     {d['T3_MJ']:>14,.0f} MJ",
              f"  well output, life              {d['well_out_MJ']:>14,.0f} MJ",
              f"  T3 / output                    {d['T3_share_of_output']:>14.4%}",
              f"  T4 financing cost as energy    {d['T4_MJ']:>14,.0f} MJ",
              f"  energy in (EROI-sized)         {d['energy_in_MJ']:>14,.0f} MJ",
              f"  (T3+T4) / energy in            {d['T3T4_share_of_energy_in']:>14.3%}", ""]
    L += ["T5 TOUCH LAYER (per year; one original balance spawns claims, parties, copies, reads)"]
    for i in (1, 2):
        t = touch_layer(i)
        L += [f"  [{_case(i)}] holdings {t['holdings']:,.0f} · machine touches {t['machine_touches_yr']:,.0f}"
              f" · human touches {t['human_touches_yr']:,.0f} (~{t['fte']:,.1f} full-time people)",
              f"         machine energy {t['machine_MJ_yr']:,.1f} MJ/yr · human-touch energy {t['human_MJ_yr']:,.0f} MJ/yr"]
    L += ["  ceiling check: human touches must fit inside staff actually employed; a case that needs more",
          "  people than exist for one well is a wrong input, not a finding (first run hit this; fixed by",
          "  charging portfolio-level claims per well and cutting human touches per holding)",
          "  measurement that settles it: count back-office staff hours per well directly (operator, lender,",
          "  insurer, each contractor's accounting) instead of building them up from touches", ""]
    L += ["T6 RECORD TAIL (logs kept, replicated, re-read, audited; runs past the last barrel)"]
    for i in (1, 2):
        r6 = record_tail(i)
        L += [f"  [{_case(i)}] log entries {r6['entries_yr']:,.0f}/yr · written {r6['tb_written_yr']:,.3f} TB/yr"
              f" · tail {r6['tail_years_after_last_barrel']} yr after last barrel",
              f"         storage {r6['storage_MJ_life']:,.1f} MJ · security re-reads {r6['reread_MJ_life']:,.1f} MJ (whole life + tail)"]
    L += ["  PENDING: hardware refresh across the tail; people who run retention, legal holds and audits", ""]
    L += ["T7 PER-ENTITY OVERHEAD (fixed stack per legal entity; scales with entity count, not output)"]
    for i in (1, 2):
        e = entity_overhead(i)
        L += [f"  [{_case(i)}] entity-equivalents carried by the well {e['entity_share']:.2f} · {e['hours_yr']:,.0f} staff h/yr"
              f" · {e['years']} yr · {e['MJ_life']:,.0f} MJ"]
    L += ["  measure from OUTSIDE the well's books (top-down floor): finance/accounting employment in the producing",
          "  region ÷ wells (labor statistics); LLC and subsidiary counts per operator (state registries, 10-K",
          "  Exhibit 21 subsidiary lists); physical signs (office floor area, electricity, weekday parking)", ""]
    L += ["BOND FOREST (structure only, PENDING): issue → underwriters → rating agencies → trustee → central",
          "  depository → dealer trades → funds and ETFs → repo collateral (rehypothecation chains) → credit default",
          "  swaps written on it; each holder keeps its own books, audits, compliance and record tail.", ""]
    L += ["PENDING (not counted, not zero): software-as-a-service and cybersecurity per well (stand-alone, R2);",
          "  OTC derivatives; audit and regulator time; lawsuits; water for server cooling;",
          "  the energy of the money system itself that every hop rides on (central banks, clearing, markets)."]
    return "\n".join(L)


if __name__ == "__main__":
    print(report())
