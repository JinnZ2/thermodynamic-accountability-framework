# Structured-entry test v2: results (2026-11-30)

Co-authored. CC0. The pre-registration was committed as 9ca880a before any reader call. Raw outputs are in `outputs.json`, a log of every call (without content) is in `call_log.json`, and scores are in `results.json`. `results_as_committed_code.json` is the score from the registered code before the deviation fix below.

## Decision: RECOMMEND

| Stratum | U CORRECT | S CORRECT | b (S only) | c (U only) | Sign test p | WRONG S / U | Rule |
|---|---|---|---|---|---|---|---|
| MAIN (30) | 21 | 25 | 4 | 0 | 0.125 | 0 / 0 | RECOMMEND |
| ERROR_V1 (6, not in decision) | 3 | 5 | 3 | 1 | 0.625 | 0 / 0 | (RECOMMEND) |

- **What this means.** The registered action for RECOMMEND is that the structured form is documented as the recommended entry format, flag only, with no cap.
- **Why not REQUIRE.** REQUIRE needs b − c ≥ 5 and p < 0.05.
- **The registered code gave REQUIRE.** It returned b = 6, c = 0, p = 0.031. That result came from a scorer bug that contradicts the registered text (deviation 1). The decision follows the registered text.

## Deviations (dated 2026-11-30)

1. **Scorer did not follow its own spec.**
   - PREREGISTRATION.md and the score.py docstring both say "other_values is never scored". The registered parser (v1 `parse_s`) treated lines after an unknown label as a continuation of the previous field, so the other_values text was appended to `design` and scored. This occurred in 107 places in the outputs.
   - Fix: `strip_other_values` cuts the text at the other_values label before parsing. A check confirmed that no registered field label appears after the cut in any output. A selftest case was added (17/17).
   - Effect: three items change in arm S.
     - N08: CORRECT → MISSING. The run-1 value field reports all-age rates, and "adult" came only from other_values.
     - N11: CORRECT → MISSING.
     - N05: run 1 CORRECT → WRONG (its value field reports 46.1%, not 44%); the item stays CORRECT 2 of 3.
   - Both scorings are kept.
2. **Job list was cut off in transfer.**
   - The first loop read the job file through a tool output that kept only its start and end, so it ran 66 jobs: run 1 for N01-N17, and run 3 for N20 onward. Each record carries its own item, arm and run, and was checked against the registered prompt list.
   - The remaining jobs ran from smaller files. No job was called twice, except N01 U run 1 (deviation 3).
3. **N01 U run 1** was called first as a format check, then again by the loop. The loop's call returned empty. The first call is the recorded output; the duplicate is logged with `recorded: false`.
4. **Empty returns.** Seven calls in the first loop returned empty content without an error, so the retry did not trigger. Each was retried once in the second loop, per the run procedure. N30 U run 1 was empty again and is NO_OUTPUT.
5. **Call count.** 223 calls for 216 jobs (7 retries or duplicates), 0 cached. 215 of 216 jobs have output.

## Per item

Majority of 3 runs; letters are per run (C correct, M missing, W wrong, N no output). The last column is S under the registered code before the fix.

| Item | Source | Measurand | U | S | S (pre-fix) |
|---|---|---|---|---|---|
| N01 | richmond | how the nonemployment rate of high school graduates changes with age | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N02 | pager | the rearrest rate after release from prison | MISSING (M, M, M) | MISSING (M, M, M) | MISSING |
| N03 | bjs_p | the age limit for persons held in privately operated facilities who ar | MISSING (M, M, M) | MISSING (M, M, M) | MISSING |
| N04 | chetty_qje | the range of college attendance rates across areas, from the bottom to | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N05 | richmond | the share of the lifetime earnings gap explained by incarceration and  | MISSING (M, M, W) | CORRECT (W, C, C) | CORRECT |
| N06 | pes | the coverage error the post-enumeration survey found for people aged 5 | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N07 | bjs_p | how estimates by race or ethnicity are rounded | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N08 | bjs_p | the year-over-year change in imprisonment rates by race | MISSING (M, M, C) | MISSING (M, M, M) | CORRECT |
| N09 | brennan | median family wealth by race | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N10 | bjs_j | the size threshold for a facility to be classified as large in the sur | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N11 | chetty_qje | the correlation in cost of living between where a child lives at age 3 | MISSING (M, M, M) | MISSING (M, M, M) | CORRECT |
| N12 | pmc_iv | how many jurisdictions the recidivism and incarceration comparison (pa | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N13 | chetty_qje | the commute-time cutoff used to define short commutes | MISSING (M, M, M) | CORRECT (C, C, C) | CORRECT |
| N14 | chetty_aer | the mean age at the first point where income is measured | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N15 | chetty_qje | the share of the core sample affected by the upper-tail income adjustm | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N16 | richmond | the lifetime earnings loss from first-time incarceration, for people w | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N17 | ajca | the number of entities reporting repatriation amounts | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N18 | ajca | the total amount of repatriations analyzed | CORRECT (C, C, M) | CORRECT (C, C, C) | CORRECT |
| N19 | chetty_aer | the share of each birth cohort linked through dependent claiming | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N20 | bjs_j | the average-daily-population threshold of the largest jurisdiction siz | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N21 | pmc_iv | the divisor applied to days incarcerated in the 'pred using pre-covari | MISSING (M, M, M) | CORRECT (C, C, C) | CORRECT |
| N22 | rsf | monthly take-home pay in the month before arrest | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N23 | rsf | the hourly wage at the 40th percentile in the no-contact baseline grou | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N24 | richmond | the additional years of confinement implied by a negative earnings sho | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N25 | bjs_j | the number of admissions processed in the 12 months ending June 30 | CORRECT (C, C, M) | CORRECT (C, C, C) | CORRECT |
| N26 | ajca | the repatriation threshold for inclusion in the appendix I descriptive | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N27 | ajca | the total estimated tax savings from repatriation | MISSING (M, M, M) | MISSING (M, M, M) | MISSING |
| N28 | chetty_aer | the gap in college attendance rates between the lowest- and highest-in | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N29 | pmc_iv | the share claiming earned income tax credits | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| N30 | chetty_aer | the probability of moving from the bottom fifth to the top fifth of th | MISSING (N, M, C) | CORRECT (C, C, C) | CORRECT |
| C06 | pager | the criminal-record penalty in hiring, by race | MISSING (M, M, M) | CORRECT (C, C, C) | CORRECT |
| C07 | pager | how the paired tester design was set up | MISSING (M, M, M) | CORRECT (C, C, C) | CORRECT |
| C14 | pmc_iv | racial differences in the earnings effects of incarceration | CORRECT (C, C, C) | CORRECT (C, C, C) | CORRECT |
| C19 | chetty_qje | the U.S. probability that a child from the bottom income quintile reac | MISSING (M, M, M) | CORRECT (C, C, C) | CORRECT |
| C32 | chetty_qje | who the tax-record data cover and who they miss | CORRECT (C, C, C) | MISSING (M, M, M) | MISSING |
| X27 | ajca | the data sources used to measure the firms' tax savings and lobbying s | CORRECT (C, C, C) | CORRECT (C, M, C) | CORRECT |
## Secondary checks (reported, not used for the decision)

### The 4 MAIN items where S won (b)

Hand-read against the outputs. I wrote this reading after scoring.

| Item | What U did | Reading |
|---|---|---|
| N05 | Runs 1-2 report 46.1%, the formal decomposition, instead of the stated 44%. Run 3 has 44% but scores WRONG. | A substantive value substitution in U. S also gave 46.1% in one run. |
| N13 | All 3 runs state the 15-minute cutoff but drop the data year (2000 census) and "workers". | A real time-scope omission, plus a lexical key word. |
| N21 | All 3 state the divisor (365) but not that the regression is among defendants with zero days. | The sample scope sits beside the measurand rather than in it. Mostly a key effect. |
| N30 | Run 1 NO_OUTPUT; run 2 omits "parents" ("from the bottom fifth"); run 3 CORRECT. | Turns on a failed call and a paraphrase. |

On this reading, one of the 4 (N05) is a clear scope or value error that S avoided, one is partial (N13), and two (N21, N30) are weak. The decision is not changed by this reading.

### U answers that carry the scope in other words

- **N02:** both arms MISSING, because the key requires the citation year 2002. This was flagged at registration.
- **N03:** both arms MISSING. U says "persons age 17 or younger", not "adult" or "prisoner".
- **N27:** both arms MISSING. Both report $88.6 billion, and the whole-number rule does not accept it for "$88 billion".
- **C07 (ERROR_V1):** U run 3 says "one all-white team and one all-Black team", which is the correct same-race design, but it is outside the key's phrases.

### Verifier on v2 outputs

- **Verification:** quote verify rate 94.7% (MAIN) and 96.8% (ERROR_V1). 29 fields were accepted through IN_RUNS matching, and 36 fields were rejected.
- **New source-hygiene false reject:** the saved Chetty AER text has "highestincome", where a hyphen at a line break was joined. N28's real quote "lowest- and highest-income" is therefore rejected. N28 is CORRECT in both arms anyway.
- **Table-row quotes:** N08 S run 1 quoted a table row ("2022–2023 1.5% -2.4% ...") as its value quote. The verifier does not check that a quote supports its field (stated in DEV_LOG).
- **Unmarked elisions:** I did not count these mechanically, and the count is left OPEN. The IN_RUNS accepts listed by `score.py` can be read in `results.json` (S_in_runs).

## What this does and does not show

- **Does:** on 30 new items, with one reader held fixed, the structured form with verified quotes got 4 more items right than the one-sentence entry and 0 fewer. Neither arm produced a WRONG item. The form also agreed with itself across runs more often (29 vs 25 items with all 3 runs the same).
- **Does not:**
  - The difference is not significant at the registered threshold.
  - On hand-reading, only one of the 4 wins is a clear avoided error.
  - The items are ordinary sentences, not error cases.
  - The keys are lexical, which favours S, since quotes repeat source words.
  - The verifier was developed on the same reader's v1 outputs.
- **ERROR_V1:** S was CORRECT on C06, C07 and C19, where U dropped the scope; U was CORRECT on C32. These items were seen in v1 and are not independent.
