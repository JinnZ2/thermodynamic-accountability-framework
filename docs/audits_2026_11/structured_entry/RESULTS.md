# Structured-entry test: results (2026-11-29)

Co-authored. CC0. This file reports the test pre-registered in `PREREGISTRATION.md`, committed at e0c5473 (2026-11-30T02:11:43Z UTC) before any reader output existed.

- Raw outputs: `outputs.json`.
- Registered scores: `results.json`, from `score.py`, unchanged.
- Post-hoc analysis, written after seeing the outputs and not used for the decision: `posthoc.py` and `posthoc_results.json`.

## Outcome: NOT ADOPTED

| | Arm U (one sentence) | Arm S (structured, verified quotes) |
|---|---|---|
| ERROR items (6): CORRECT / WRONG / MISSING | 2 / 0 / 4 | 3 / 0 / 3 |
| CONFIRMED items (12): CORRECT / WRONG / MISSING | 11 / 0 / 1 | 6 / 0 / 6 |
| S quote verification rate | — | 65.7% (ERROR), 79.7% (CONFIRMED) |

- **REQUIRE needed** S CORRECT ≥ 5 of 6 on ERROR. S got 3.
- **RECOMMEND needed** S to beat U by at least 2 on ERROR (it beat U by 1), and S to be no worse than U − 1 on CONFIRMED (it was 5 worse).
- **Both bars fail.** Nothing changes in DRT, PRT or PGL.

## Per item

| Item | U | S | What happened |
|---|---|---|---|
| C06 (place) | MISSING | CORRECT | The U sentence gave 60% vs 30% with no place. The S place field quoted New York City. |
| C07 (design) | MISSING | CORRECT | The U sentence named both same-race pairs, but in words outside the key ("one pair of white applicants and one pair of Black applicants"). S's design field matched the key. The U miss is a key limit that was stated before the run. |
| C14 (comparison group) | CORRECT | MISSING | The U sentence said "Black and non-Black". S quoted "Black" and "Not black" from the HTML table, and the verifier rejected those quotes as table layout. |
| C19 (sample for 7.5%) | MISSING | CORRECT | The U sentence gave 7.5% with no sample. S's sample field gave the 1980–82 core sample. |
| C32 (non-filers) | MISSING | MISSING | Neither arm mentioned information returns. Both said that parents who never file cannot be linked, which is true, but narrower than the key. |
| X27 (instrument) | CORRECT | MISSING | S's value quote was reworded by the reader ("Using this measure, there was..." vs the source's "This measure gives..."), and other fields failed on layout. |
| C02, C03, C08, C23, C24, C34 | CORRECT | CORRECT | — |
| C13, C31, C52 | CORRECT | MISSING | Real quotes were rejected by the verifier: PDF column interleaving (C13), slide layout (C31), and multi-part quotes (C52). |
| C16 | CORRECT | MISSING | **Form defect.** The single value slot led the reader to choose a different statistic (absolute mobility rank 35.8) instead of the 4.4% asked about. The U sentence gave both. |
| C48 | CORRECT | MISSING | **Scorer defect.** The reader returned the form as a markdown table, which `score.parse_s` reads as zero fields. |
| C50 | MISSING | MISSING | S also came back as a table. Post-hoc, S still misses the 0.1% figure and the citizenship rule. |

## Post-hoc analysis (not used for the decision)

- **Parser.** A table-aware parser (`posthoc.py`) recovers C32, C48 and C50. S then scores 3/6 on ERROR and 7/12 on CONFIRMED, so the decision is unchanged.
- **Unverified quotes.** Of the fields whose quotes failed, splitting multi-part quotes ("A" and "B", bullets) verifies most of them. Of the parts still failing, a search of the saved text found:
  - **real but laid out differently:** C14 (HTML table row), C02 (two-column PDF), C31 (slide layout);
  - **reworded by the reader:** 1, X27's value quote.
  - So nearly all the quotes were real. Most of the verification failures are a weakness of my verifier on PDF columns, tables and slides, which is the source-hygiene problem again. They are not fabrication by the reader.

## What this shows

- **Where the scope fields were filled, they did their job.** On the three transfer errors where the one-sentence arm dropped scope (C06 place, C19 sample, and C07 design under the key), the structured fields carried the right scope. This matches the mechanism the test was built to probe.
- **This implementation lost more than it gained.** The losses came from three parts of the build, not from the idea of the fields:
  - a verifier that cannot read tables, slides or two-column PDFs (4 items);
  - a parser that expected one layout (2 items);
  - a single value slot that let the reader choose a different statistic (C16).
  - The registered result is a fair verdict on this version. It is not a verdict on structured entry as such, and it is not evidence for it either.
- **A fresh blind reader made no WRONG entries in either arm.** Its failures were omissions (MISSING), not substitutions. My original errors included substitutions ("white" for "non-Black"; Milwaukee for New York City). This is one run of 18 items, but it is consistent with those errors coming in during my own compression of the claims, in context, rather than from the sources.

## What a v2 would need (not done here)

A v2 would need a new pre-registration, run on **new items**. These 18 items have now been seen, so tuning on them would be overfitting.

- **A layout-tolerant verifier:** split multi-part quotes, tolerate table cells and column interleaving, and use an unchanged-word rule instead of exact substrings.
- **A value slot tied to the measurand,** so the form asks for the value of the named quantity and not "a value".
- **Format-agnostic parsing.**
- **Several runs per item**, to measure the reader's variance.
- **New ground truth:** new claims, with verbatim answers established before the reader runs.

## Deviations

- **D1.** The first batch hit the tool's parallel-call limit (16 in flight). 20 calls returned an error and no output: C08, C13, C16, C23, C24, C31, C34, C48, C50 and C52, both arms. Only these calls were reissued, in batches of 6, and the list is recorded in `outputs.json` under `_reissued_after_concurrency_error`. No call that returned content was rerun.
- **D2.** `posthoc.py` was written after seeing the outputs. Its results are reported and not used for the decision.

## Limits

- One run per item, 18 items.
- I wrote the measurands and keys knowing the errors; the reader did not know them.
- The keys are lexical. C07's U sentence was correct in substance but scored MISSING, a key limit stated before the run, and it is left as scored.
