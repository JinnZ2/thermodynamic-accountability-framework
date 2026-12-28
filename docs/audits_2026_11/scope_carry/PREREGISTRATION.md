# Scope-carry check: pre-registration (2026-11-29)

Co-authored. CC0. This file, `items.json`, `source_text_sha256.txt` and `tools/scope_carry_check.py` are committed before the check is run on any audited claim. Results go in `RESULTS.md` and `results.json`. This file is not edited afterwards, and any deviation gets a dated note in RESULTS.md.

## Question

The read-depth audit (`../read_depth/RESULTS.md`) found 6 errors. In each one, the source stated the scope correctly, and the scope (which group, which sample, compared to whom) was lost when the claim was shortened. These are transfer errors, which are a different problem from source hygiene.

The question here is whether a mechanical check, which requires a claim to carry its scope and requires the source to state that scope in the same sentence as the claim, would have caught those 6 errors at entry, and how often it fires on claims that were correct.

## The check (`tools/scope_carry_check.py`)

The check is lexical and does not judge truth.

- **Rule A, completeness (claim text only):**
  - A1: a comparison that names fewer than two groups.
  - A2: a value with no group or sample.
  - A3: a value with no time or sample.
  - A4: nothing checkable at all.
- **Rule B, co-location (claim vs source text):**
  - The anchor is the claim's first value, or its first group or place if it has no value.
  - At least one source sentence that contains the anchor must also contain every group, place, time and sample token in the claim.
  - B1: the anchor is not in the source.
  - B2: the anchor is found, but some scope tokens are missing from the best sentence; the missing tokens are listed.
- **Window:**
  - Primary (W0): the anchor sentence only.
  - Secondary (W1): the anchor sentence plus one sentence on each side, reported but not used for the decision.
  - The synthetic selftest shows why W1 is weaker: a neighbouring sentence about another group can satisfy it.
- **Fixed in the code:** the lexicon (groups, places, time, sample and value patterns) is fixed in the committed code. Changing it after the run is a deviation.

## Items (`items.json`)

- **ERROR (6):**
  - C06, C07, C14, C19 and C32, as entered;
  - X27, the pilot's correction to C27, which the read-depth audit found to be an overcorrection.
- **CONFIRMED (49):** every other read-depth claim with saved source text.
- **Excluded (1):** C29, because the UNECE PDF returns a bot-check page and no text was saved. C27 (original wording) is in CONFIRMED.
- **Source texts:**
  - Source texts are the files used in the read-depth audit, plus the three repository files from `git show` at the pinned commits.
  - Hashes are in `source_text_sha256.txt`.
  - The texts are not committed, because of copyright; the read-depth RESULTS.md lists their URLs.

## Metrics (fixed before running)

- **Catch rate:** flagged ERROR items / 6, at W0.
- **Fire rate:** flagged CONFIRMED items / 49, at W0, with a Wilson 95% interval.
- **Breakdown:** Rule A alone, Rule B alone, and W1, each reported for both rates.
- **Per item:** the flags, and the best window found.

## Decision rule (fixed before running)

| Outcome | Condition (W0, Rules A and B together) | Action |
|---|---|---|
| **GATE** | catch ≥ 5 of 6 and fire rate ≤ 20% | A flagged claim cannot enter as MEASURED. It is capped at DERIVED in DRT and PRT, with flag `SCOPE_NOT_CARRIED`. |
| **FLAG** | catch ≥ 4 of 6 and fire rate ≤ 40% | Flag only, with no cap. |
| **NOT ADOPTED** | anything else | The rule is recorded as tested and failed, with the per-item reasons. Nothing changes in DRT or PRT. |

A fire on a CONFIRMED claim is not always a false alarm. A correct claim can still leave its scope out. Every fire on a CONFIRMED item is listed, so it can be read either way, but the decision uses the counts above as registered.

## Expected weaknesses, stated before running

- **X27 will probably not be caught.** Its error was wrongly saying the original wording was absent. Its content (10-K, Senate filings) is in the source, and a lexical co-location check cannot see "the original was also right".
- **C07 (design inverted) may not be caught.** Design is a relation between tokens, and the lexicon only checks whether tokens are present.
- **Shortened claims may fire often.** Correct claims that rely on scope defined in a nearby paragraph (for example, a cohort defined once at the top of a section) will fire under W0. This is the cost the fire rate measures.

## Known limits

- **The designer knew the 6 errors when writing the lexicon.** For example, "non-black" is in it, and that term matters for C14. The categories are generic (race and ethnicity groups, sex, age group, role, place, year), but this is a source of bias. An independent re-run on new claims is the real test.
- **The sample is small** (6 errors), so the catch rate's interval is wide.
- **Lexical only.** The check can show that scope tokens are present together. It cannot show that they are related the way the claim says.
