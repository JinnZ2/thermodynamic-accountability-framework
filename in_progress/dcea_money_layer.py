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
    L += ["PENDING (not counted, not zero): software-as-a-service and cybersecurity per well (stand-alone, R2);",
          "  OTC derivatives; audit and regulator time; lawsuits; water for server cooling;",
          "  the energy of the money system itself that every hop rides on (central banks, clearing, markets)."]
    return "\n".join(L)


if __name__ == "__main__":
    print(report())
