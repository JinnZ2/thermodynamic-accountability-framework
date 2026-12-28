# Structured-entry test: pre-registration (2026-11-29)

Co-authored. CC0. This file, `items.json` and `score.py` are committed before any extractor output exists. Raw outputs go in `outputs.json`, and scores go in `results.json` and `RESULTS.md`. This file is not edited afterwards, and deviations get dated notes in RESULTS.md.

## Question

The read-depth audit found 6 errors where scope (which group, which sample, compared to whom) was lost between a correct source and a shortened claim. The lexical scope-carry check (`../scope_carry/`) could not detect these after the fact. It fired on 78% of correct claims and caught only 1 error for the intended reason.

This test checks the other direction: change how a claim is entered. The proposal is that every claim is entered as separate fields (value, measure, groups with both sides of any comparison, sample, place, time, design), each with a verbatim quote that must verify against the source. Does this carry scope correctly more often than a one-sentence entry, when the same reader does both?

## Design

- **Reader.** The extraction model behind the fetch tool reads each source URL. It has no access to this conversation, the audit results or the answer keys, so with respect to the known errors it is blind.
- **Two arms, same reader, same source, same measurand.**
  - **U (unstructured):** "Read this source. In one sentence, state what it finds about: {measurand}. Use only this source."
  - **S (structured):** the field form in `score.py` (`PROMPT_S`), with a verbatim quote required for each field.
- **Measurands are neutral.** They name the topic, not the scope dimension that went wrong. For example, C14 is "racial differences in the earnings effects of incarceration", and it does not mention the comparison group.
- **Items (`items.json`), 18 in total:**
  - **ERROR (6):** C06, C07, C14, C19, C32 and X27 from the read-depth audit.
  - **CONFIRMED (12):** a random sample, drawn with `random.Random(20261129).sample` from the 46 CONFIRMED claims that have saved text and are not repository files. Drawn before this file was written: C02, C03, C08, C13, C16, C23, C24, C31, C34, C48, C50, C52.
- **One run per item per arm.** There are no reruns and no prompt changes after seeing outputs.

## Scoring (`score.py`, mechanical)

- **Answer keys.** Each item has `key_require`, a list of groups of which at least one alternative must appear, and `key_wrong`, a list of tokens that mark the known wrong scope. Both are written from the read-depth audit's verbatim quotes.
  - **CORRECT:** every required group is present.
  - **WRONG:** not CORRECT, and a wrong token is present.
  - **MISSING:** otherwise.
- **Arm U** is scored on its sentence.
- **Arm S** is scored only on fields whose quote verifies against the saved source text.
  - A quote verifies if, after normalization, it is a substring of the source, or if at least 80% of its 5-word shingles appear in the source.
  - Fields with unverified quotes are dropped from the score and reported separately.
  - This is the "teeth" of the proposal: a field nobody can point to does not count.

## Metrics (fixed before running)

- **Primary:** CORRECT / WRONG / MISSING counts by arm, on ERROR items and on CONFIRMED items.
- **Secondary:**
  - the quote verification rate in arm S;
  - arm S scored on unverified fields (reported, not used).

## Decision rule (fixed before running)

| Outcome | Condition | Action |
|---|---|---|
| **REQUIRE** | S CORRECT ≥ 5 of 6 on ERROR, S WRONG = 0 on ERROR, and on CONFIRMED S CORRECT ≥ U CORRECT and S WRONG ≤ U WRONG | New `MeasurementRoot`s in DRT need the structured fields with verified quotes. Without them, the root is capped at DERIVED with flag `SCOPE_FIELDS_MISSING`. |
| **RECOMMEND** | S CORRECT exceeds U CORRECT on ERROR by at least 2, and on CONFIRMED S CORRECT ≥ U CORRECT − 1 and S WRONG ≤ U WRONG | The structured form is documented as the recommended entry format. Flag only, no cap. |
| **NOT ADOPTED** | anything else | Recorded as tested and failed, with per-item outputs. |

## Expected weaknesses, stated before running

- **X27 may be CORRECT in both arms.** Its error was a correction made against wording that was already right. The source describes both its audited tax disclosures and its Senate lobbying data, so a fresh reader should state both.
- **Design keys are lexical.** C07's key looks for same-race pair phrasing, and a correct paraphrase outside the key would score MISSING.
- **Substring matching.** Some keys can be satisfied by a longer word: "black" is inside "non-black", and "men" is inside "women". The keys were written with this in mind, but it is a known source of error.
- **The reader is an LLM extraction pass.** The read-depth audit graded this depth EXTRACTED, flag-only. This test does not show that the structure makes extraction verbatim-grade. It shows only whether, with the reader held fixed, structure plus verified quotes carries scope better.

## Known limits

- I wrote the measurands and keys knowing the 6 errors. The reader did not know them.
- The sample is small: 6 ERROR and 12 CONFIRMED items, one run each.
- The reader's output can vary between runs. A single run is a sample, not a rate.
