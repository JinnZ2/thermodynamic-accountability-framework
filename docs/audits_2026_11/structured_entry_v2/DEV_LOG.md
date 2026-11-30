# Structured-entry v2: verifier development log (2026-11-30)

Co-authored. CC0. This is development, not a test. Every number below was produced on v1 outputs (`../structured_entry/outputs.json`) and the saved source texts, and the verifier was changed after seeing them. These numbers show only that the verifier fits the data it was built on. They are not evidence of how it does on new outputs. The v2 run (see `PREREGISTRATION.md`, DRAFT) uses new items for that reason.

## Why a new verifier

In v1, arm S lost fields because the quote check (substring, or at least 80% of 5-word shingles) rejected real quotes when the saved text was laid out in columns, slides or tables. See `../structured_entry/RESULTS.md` and `posthoc.py`. That was a source-hygiene failure (how the text was extracted), not a transfer failure (what the reader wrote).

## Dev set (`devset.py`, seed 20261130)

- **Positives:** every quote part in v1 arm S outputs. A part that occurs contiguously in the saved source after normalization is labelled REAL automatically. The rest are labelled by hand in `labels.json` (17 parts), each with the reason.
- **Hand labels:**
  - 13 REAL (layout): C02 ×4 (two-column PDF), C03 (table widget text), C31 ×7 (slide cells), C50 (footnote digit).
  - 1 REAL (elided): C16 design. Two real sentences were joined with the middle sentence dropped and no ellipsis. The words are the source's, in order, so this counts as REAL. Note: in the session summary I first called this a false accept; on reading the source again it is an elision, not a splice of altered text. Recorded here as a correction.
  - 2 ALTERED: X27 value (reworded), C48 time (two clauses recombined).
  - 1 NOT_A_QUOTE: C31 place ("NOT STATED"), excluded.
- **Negatives, made from REAL parts:**
  - NUM: one digit changed by 1.
  - GROUP: one group word swapped (black↔white, men↔women, children↔parents, and so on).
  - CROSS: a REAL part from a different source.
- **Collision rule (added in r2):** a negative whose text occurs verbatim in its target source is not a fabrication. It is excluded and listed as a COLLISION.

## Iterations

| Rev | Change | REAL accepted | ALTERED (hand) | NUM | GROUP | CROSS |
|---|---|---|---|---|---|---|
| r0 | Exact, or all tokens in order within 3n+40 source tokens; 1-token parts uncheckable | 141/141 exact, 17 unlabelled | not scored | 1/89 | 3/41 | 2/141 |
| r1 | In-order replaced by runs: consecutive runs of at least 3 tokens (last at least 2); parts under 6 tokens must be exact; letters and digits kept as one token ("w2") | 139/147, 8 unlabelled | 0/3 | 0/91 | 0/42 | 1/147 |
| r2 | Tokenizer fix: decimals no longer glued to a preceding word ("sections.1"), which r1 had broken | 148/155 | 0/3 | 0/97 | 0/44 | 3/155 |
| r2 + collision rule | Three CROSS negatives were "in the u.s.", which occurs verbatim in each target source. Excluded as collisions | 148/155 (95.5%) | 0/3 | 0/97 | 0/44 | 0/152 |
| r3 (reverted) | Parts under 4 tokens uncheckable | 144/155 | 0/3 | 0/97 | 0/44 | 3/155 |

The run counts differ between revisions because the tokenizer change moves parts between "exact" and "needs a hand label", and the negatives are built from REAL parts.

r3 lowered recall and did not remove the three CROSS accepts (other parts in those fields still carried them). It was reverted, and r2 is the draft verifier.

## What r0 got wrong, and why

- **NUM "w3 earnings":** r0 split "w3" into "w" + "3" and found both, in order, near "W2". Fixed in r1 by keeping letters and digits together.
- **GROUP swaps (C08 ×2, C34):** r0's in-order match skipped the original word and matched the swapped word to a later occurrence in the same passage (for example, "white" later in the Brennan sentence that begins with "Black"). Fixed in r1 by requiring runs of at least 3 tokens, so a swapped word breaks its run.
- **CROSS "not black" (2-token parts):** a 2-token in-order match is nearly meaningless. Fixed in r1: parts under 6 tokens must be exact.

## Remaining REAL rejections (7), all layout

- **C02 value and groups (BJS two-column PDF):** "(231 per" ends one column line and "100,000)" begins the next after the other column's text. This leaves a final run of 1 token.
- **C31 ×5 (Texas slides):** table cells ("Yes", "No", "Middle Series") split phrases into runs of 1-2 tokens.

This is the known cost of the run rule. It is recorded as a selftest case ("KNOWN COST"). It is clustered: 7 rejections from 2 of the 13 source texts. Pooled recall (95.5%) hides that, so v2 reports recall per source.

## What this does not establish

- The verifier checks that the words exist in the source, in order. It does not check that the quote supports the field it was put in.
- Dev-set performance was tuned on these data. Held-out performance is unknown until v2.
- A hand label is my reading of the saved text. The C02 sample-quote label is marked "probable", because I did not confirm the column layout from the PDF.
