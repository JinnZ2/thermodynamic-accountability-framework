# Position Reasoning Trace (PRT) v0.1

Co-authored. CC0. Status: PROPOSED.

- Code: `core/position_reasoning.py` (checks 1–5, selftest 32/32) and `tools/reasoning_trace_check.py` (check 6, selftest 8/8).
- Builds on DRT (`core/denominator_trace.py`) and PGL (`core/position_gradient.py`), and changes neither.

## Purpose (user direction, 2026-11-29)

To someone who has lived it, these steps can seem like common sense. A statistical reasoner skips them. It treats money as equal to energy for everybody, whatever their skin color, whether they were born on a reservation or in a poor area, or into a working-class family. That is not true.

PRT's aim is to show the process of reasoning through this, so each step is written down and can be contested at that step (PGL §7). It takes no position and gives no verdict.

## The six checks

| # | check | function | what it blocks |
|---|---|---|---|
| 1 | position before conversion | `convert(usd, rate, for_position, hops)` | Converting money to energy without saying whose rate it is. It is REFUSED with no position, and REFUSED if the rate has no measurement root. An average rate gets the labels ASSUMED and `GRADIENT_UNCHECKED`. |
| 2 | inference-hop log | `carry(value, target_scope, hops)` | Silent transfer of a value to another scope. Every scope field that differs (place, population, cohort, age, unit of analysis) needs a `Hop` with a reason. An unlogged hop gives `UNTRACED_TRANSFER`. A hop can never stay MEASURED. |
| 3 | coverage | `coverage_check(coverage, target_groups)` | Reading absence from the data as zero effect. A dropped or undercounted group is reported as NOT_OBSERVED. |
| 4 | spread | `summarize(per_position)`, `average_check(claim)` | Averaging the gradient away. The mean is withheld if any position is PENDING. A mean over mixed positions with no spread is flagged. |
| 5 | lineage | `trace_lineage(lineage)` | Treating birth class as a given. Birth class carries the previous generations' ledger. Historical transfers are sourced or UNLOCATED, the chain must declare where it stops and why, and birth class takes the weakest grade along the chain. |
| 6 | text checker | `python tools/reasoning_trace_check.py FILE` | The same jumps in prose or model answers. It flags CONVERSION, COMPARISON, AVERAGE and GENERALIZE sentences that are missing position, scope, hops, coverage or spread. |

For check 6, a sentence can satisfy the checker with an inline tag:

```
[PRT position=households, reservation X; scope=2023 survey; hops=none; coverage=household population; spread=range 2.0-3.0]
```

The checker is lexical. It misses paraphrases and flags some sentences that are fine, so a flag is a prompt to check that step, not a verdict. Run on `docs/position_gradient_v0.1.md`, it flags 14 sentences, including table rows that give scope but not coverage. Those flags are left in place as found.

## Coverage roots found (2026-11-29)

| dataset | who is dropped or undercounted | share | grade | source |
|---|---|---|---|---|
| Chetty et al. 2014, core sample (children born 1980–82) | children whose parents never filed 1996–2012 (cannot be linked) | about 5% of 1980–91 children unlinked; upper bound for this rule | DERIVED | [NBER w19843](https://www.nber.org/system/files/working_papers/w19843/w19843.pdf) |
| same | non-citizens in 2013 (citizenship requirement) | PENDING | PENDING | same |
| same | children of parents with zero or negative mean income 1996–2000 | 1.2% | DERIVED | same |
| same | self-employment income of non-filers (coded 0); years with no return and no information return (income 0) | PENDING | PENDING | same |
| 2020 Census, measured by the PES | American Indian / Alaska Native people living on reservations | net undercount 5.64% (SE 2.72) | DERIVED | [Census Bureau](https://www.census.gov/newsroom/press-releases/2022/2020-census-estimates-of-undercount-and-overcount.html) |
| same | people in group quarters, including prisons (outside the PES measurement) | PENDING | PENDING | [Texas Demographic Center slides](https://demographics.texas.gov/Resources/TDC/Conference/873b9156-f680-4fdf-bd5a-828252d98dde/20220525_2020CensusCoverageResultsFrom.pdf) |

The PES itself reports non-Hispanic White as overcounted by 1.64% in 2020 ([Census Bureau](https://www.census.gov/newsroom/press-releases/2022/2020-census-estimates-of-undercount-and-overcount.html)). An undercount on one side and an overcount on the other both move any per-capita rate computed from these counts.

The PES measures coverage of the household population only. A per-capita rate for incarceration, for example, uses a population count whose coverage error for people in prisons was not measured by the PES.

## Dated note, 2026-11-29 (correction to a chat statement, kept beside the original)

- **Original (chat, same day):** "Tax-record mobility studies miss people who don't file."
- **Correction:** this is too broad for Chetty et al. They use W-2, 1099-G and SSA-1099 information returns for parents in years they don't file. They lose parents who never file in 1996–2012, because those parents cannot be linked to the child; the paper links about 95% of 1980–91 children ([NBER w19843](https://www.nber.org/system/files/working_papers/w19843/w19843.pdf)). The specific exclusions are in the table above.
- **How found:** the paper's data section was read after the chat statement.

## Reservation candidate terms (all PENDING, no source traced)

These come from the user's framing and are entered as candidate transfers with no magnitude:

- Trust land limits the use of land as loan collateral.
- Distance to jobs raises the energy cost of earning a dollar (\(a\)).
- Distance and prices raise the energy cost per dollar spent (\(1/b\)).

Each one needs a measurement root before it carries a number.

## What v0.1 does not do

- **It does not estimate any rate.** The demo rates are CONSTRUCTED. Only the coverage rows above are sourced.
- **It does not rank grades inside NOT_MEASURED.** ASSUMED and PROJECTED are reported as a set (`not_measured_grades`), as in DRT.
- **It does not decide whether a hop's reason is good.** It only requires that the hop is written down.
- **It does not parse meaning.** Check 6 matches words.

## Open items

- A coverage table for each dataset PGL uses (BJS, Brennan, Richmond Fed, RSF, and the PMC judge-assignment study).
  - Dated note, 2026-11-29: done in `docs/position_gradient_v0.1.md` §4b. Richmond Fed and Pager are also added as coverage fixtures in code. Building the table found three errors in the PGL roots, corrected as dated notes there.
- A measured \(a\) and \(b\) for at least one reservation position, replacing the PENDING demo rate.
- Lineage fixtures with sourced historical transfers.
- Testing check 6 against a set of real model answers to measure its miss and false-flag rates.
