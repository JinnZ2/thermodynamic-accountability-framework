# Scope-carry check: results (2026-11-29)

Co-authored. CC0. This file reports the check pre-registered in `PREREGISTRATION.md`, committed at 70292ec (2026-11-30T02:04:06Z UTC) before the check was run on any audited claim. The per-item flags, extracted fields and best windows are in `results.json`. The pre-registration is not edited.

## Outcome: NOT ADOPTED

| Measure (W0 unless stated) | Result | Registered bar |
|---|---|---|
| Catch rate, Rules A + B | 4 of 6 | GATE ≥ 5; FLAG ≥ 4 |
| Fire rate on CONFIRMED, Rules A + B | 38 of 49 = 77.6% (Wilson 95%: 64.1–87.0%) | GATE ≤ 20%; FLAG ≤ 40% |
| Rule A alone | catch 3/6, fire 30/49 = 61.2% (47.2–73.6%) | — |
| Rule B alone | catch 4/6, fire 19/49 = 38.8% (26.4–52.8%) | — |
| Rules A + B at W1 | catch 4/6, fire 35/49 = 71.4% (57.6–82.2%) | — |

The catch rate meets the FLAG bar, but the fire rate fails both bars. By the registered rule, the check is NOT ADOPTED, and nothing changes in DRT or PRT. The tool stays in `tools/` as a tested-and-failed instrument, so the result can be rerun.

Rule B alone came close on fire rate (38.8%, under the 40% bar) with the same 4 catches. The registered decision uses Rules A and B together, so Rule B alone is not adopted on that basis. Reading it as a pass would be choosing a metric after seeing the data.

## Why the 4 catches were caught

The registered metric counts a flag as a catch whatever the reason. Reading the flags shows that most catches were not for the reason the check was built for:

| Item | Flag | Caught for the intended reason? |
|---|---|---|
| C14 (Black vs non-Black read as a racial difference) | A1_COMPARISON_ONE_SIDED: "racial difference" with no groups named | **Yes.** The claim compares without naming the sides. Naming them would have forced the question "compared to whom?". |
| C19 (40 million attached to the 7.5% statistic) | B2: sample token "n >" not in the sentence | **No.** The window it found is the abstract's "more than 40 million children" sentence. It missed only because the literal "n >" is not in that sentence. The check never saw the 7.5% statistic, because the claim text does not contain it. |
| C07 (design inverted) | A4_UNANCHORED, B1 | **No.** The lexicon found nothing to check in "race varied, record held fixed". The flag means the check could not read the claim. |
| C32 (non-filers) | A4_UNANCHORED, B1 | **No.** It fired for the same reason as C07. |
| C06 (Milwaukee) | none | Missed. "Milwaukee" is in the source, so the place is trivially co-located. |
| X27 (overcorrection) | none | Missed, as predicted before the run. |

Caught for the intended reason: 1 of 6.

## Why it fired on correct claims

These are descriptive groups of the 38 fires, not used for the decision:

- **Shorthand register entries (most of the Rule A fires).** Claims like "Charlotte 4.4%", "$282.7M lobbying" and "Lifetime earnings lost, white: $267,000" leave out the year or the group, because the register was written as shorthand next to its source. Rule A is right that they don't carry their scope. These fires are real incompleteness, not false alarms, but they are not errors either.
- **Scope set once, at the top.** In C28 and C30, "2020" is in the heading and not in the result sentence. In C01 and C37, "yearend" is in the table title. W0 requires the scope in the same sentence, and sources don't write that way.
- **Text extraction.** C02 failed B1 because the PDF's two columns interleave, so "231 per 100,000" is split across the column break. This is a source-hygiene problem leaking into the transfer check.
- **Not stated in the source.** C48's 464,919 is our sum, not a number the paper prints. That B1 fire is correct.
- **Lexicon gaps.** C18, C38, C42, C49, C52, C54, C55 and C27 have no lexicon token, so they get A4/B1. The lexicon is too narrow for design, method and exclusion claims.

## What this tells us

- **Scope loss is a relation, not a missing word.** The errors were "this number belongs to that sample" (C19), "this comparison is against that group" (C14), and "this place belongs to that study" (C06). Word lists can see whether tokens are present, but not how they are related. A lexical detector was the cheapest version to test, and it does not separate errors from correct shorthand.
- **The one intended catch points to a structural fix rather than a detector.** C14 was caught because the claim had a comparison with no named sides. That fits the other direction proposed in the last exchange: make the entry itself structured, with the comparison group, sample, place and time as separate fields, each quoted. That is a change in how claims are entered. It was not tested here, and it would need its own pre-registration.
- **Source hygiene and transfer error showed up as separate problems again.** One fire (C02) came from PDF extraction. The rest came from how claims are written and from what the lexicon can read.

## Deviations

- None in method.
- One lexicon gap is noted and **not fixed**: VALUE_PAT does not capture "40 million" as a value. Fixing it after the run would be a post-hoc change.

## Limits

- The designer knew the 6 errors when the lexicon was written. The bias would favour catches, and the check still failed.
- With 6 errors, the catch interval is wide.
- The 49 CONFIRMED claims are register shorthand, not sentences a reader would see. A check aimed at full sentences (such as PRT's text checker) would see different inputs.
