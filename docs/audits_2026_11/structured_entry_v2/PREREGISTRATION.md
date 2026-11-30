# Structured-entry test v2: pre-registration (DRAFT, 2026-11-30)

**Status: DRAFT. Not registered.** It becomes registered only when the user approves it in the thread and it is committed with items, keys and code, before any reader output exists. After that it is not edited, and deviations get dated notes in RESULTS.md.

Co-authored. CC0.

## Question

v1 (`../structured_entry/`) was NOT ADOPTED. Arm S lost fields for three reasons:

1. the quote verifier rejected real quotes when the source was laid out in columns, slides or tables;
2. the parser missed table-formatted answers;
3. a single value slot could not hold the value the measurand asked for (C16).

None of these is about whether structure carries scope. v2 asks the v1 question again with those three causes removed, on new items: with the reader held fixed, does a structured form with verified quotes carry the stated value and its scope correctly more often than a one-sentence entry?

## Changes from v1

| v1 cause | v2 change | Where |
|---|---|---|
| Verifier rejected layout-split quotes | Layout-tolerant verifier r2 (runs of 3+ tokens; short parts exact) | `verifier.py`, `DEV_LOG.md` |
| Parser missed tables | Format-agnostic parser (JSON, key: value lines, markdown tables) | `v1_parse.py` (copied from `../structured_entry/posthoc.py`) |
| Single value slot | The value slot is tied to the measurand: "the value of {measurand}". Other values reported go in a separate "other_values" list that is not scored. | prompt, to be fixed in `score.py` at registration |
| Multi-part quotes rejected | Quote parts split at quote pairs, ellipses, bullets and " / "; each checkable part must verify | `verifier.py` |

## Verifier gate (must pass before any v2 run)

Measured on the v1 dev set with `devset.py`, and reported by revision in `DEV_LOG.md`:

- REAL recall ≥ 95% pooled, with recall reported per source.
- NUM and GROUP negatives: ≥ 99% rejected.
- CROSS negatives (excluding verbatim collisions): 100% rejected.
- All hand-labelled ALTERED parts (X27, C48) rejected.

r2 result: REAL 148/155 (95.5%), NUM 0/97 accepted, GROUP 0/44, CROSS 0/152, ALTERED 0/3. **The gate passes, but it was set and met on the data the verifier was tuned on, so it is a consistency check, not evidence.** The verifier is frozen at registration (SHA-256 recorded).

## Items (new; v1 items excluded)

- **Pool:** the saved source texts listed in `../scope_carry/source_text_sha256.txt`, excluding empty or bot-check files (pes_report, UNECE).
- **Candidates:** sentences that contain at least one number and at least one scope token (a group, place, time or sample word from a fixed lexicon written into `sample_items.py` at registration). Sentences that overlap any v1 item's key quote are excluded.
- **Draw:** 30 items with `random.Random(20261201)`, at most 4 per source.
- **Per item, written before any reader run:**
  - **measurand:** a neutral topic phrase, naming what is measured but not the scope that a shortened claim could lose;
  - **key_value:** the number as it appears;
  - **key_scope:** required scope groups, taken verbatim from the sentence (alternatives allowed);
  - **key_wrong:** scope tokens that would be a substitution (for example, the other side of a comparison).
- I write the measurands and keys. The reader never sees them.

## Reader and arms

- **Reader:** the fetch tool's extraction model, with the source URL, `cache_enabled=false`, in batches of at most 6 parallel calls.
- **U:** "Read this source. In one sentence, state what it finds about: {measurand}. Use only this source."
- **S:** the field form (value of the measurand, measure, groups with both sides of any comparison, sample, place, time, design), with a verbatim quote for each field.
- **k = 3 independent runs per arm per item:** 30 × 2 × 3 = 180 calls. No reruns, and no prompt changes after any output is seen.

## Scoring (mechanical, `score.py`)

- **Per run:**
  - CORRECT: key_value present and every key_scope group present.
  - WRONG: not CORRECT, and a key_wrong token, or a different number in the value slot, is present.
  - MISSING: otherwise.
- **Arm S** is scored only on fields whose quote verifies. **Arm U** is scored on its sentence.
- **Per item:** the majority of 3 runs; with a 1-1-1 split, the item is MISSING.
- **Secondary, reported but not used for the decision:**
  - quote verification rate;
  - arm S scored on unverified fields;
  - run-to-run agreement;
  - verifier performance on v2 outputs. Every IN_RUNS accept and every rejection is hand-checked and reported, but hand checks do not change scores.

## Decision rule

- b = items where S is CORRECT and U is not; c = items where U is CORRECT and S is not.
- WRONG counts are per item.

| Outcome | Condition | Action |
|---|---|---|
| **REQUIRE** | b − c ≥ 5, exact two-sided sign test on (b, c) p < 0.05, and S WRONG ≤ U WRONG | New `MeasurementRoot`s need the structured fields with verified quotes, or are capped at DERIVED with flag `SCOPE_FIELDS_MISSING` |
| **RECOMMEND** | b > c and S WRONG ≤ U WRONG | Documented as the recommended entry format; flag only |
| **NOT ADOPTED** | anything else | Recorded as tested and failed, with per-run outputs |

## Expected weaknesses, stated before running

- **The items are not error items.** v1's ERROR items came from my own transfer errors. v2 samples ordinary sentences, so it measures how well scope is carried in general, not on the cases where I failed. If U is already near ceiling, b will be small and NOT ADOPTED is likely, even if structure helps on hard cases.
- **The keys are lexical.** A correct paraphrase of scope can score MISSING in arm U. Arm S quotes tend to repeat source words, which biases toward S. The secondary check reports U MISSING items whose sentence carries the scope in other words, hand-read and not used for the decision.
- **The verifier was developed on v1 outputs** from the same reader. Its known cost is rejecting slide and two-column quotes with 1-2 token runs. Sources with that layout (BJS, Texas slides) may lose S fields.
- **Unmarked elisions pass.** The run rule accepts a quote with a whole source sentence dropped and no ellipsis (C16 in the dev set). The words are the source's, but dropping a sentence can change what the quote appears to say. v2 reports these as a secondary count.
- **Same reader, both arms.** This tests the form, not the reader.

## Known limits

- I choose the measurands and keys, so wording choices can favour either arm.
- 30 items, 3 runs each.
- The reader is an LLM extraction pass, graded EXTRACTED in the read-depth audit. A pass here would not make extraction verbatim-grade.

## Open choices for the user before registration

- Whether 30 items and k = 3 are enough, given the call cost (180 calls).
- Whether to add the 6 v1 ERROR items back as a separate, clearly non-independent stratum. They were seen in v1, so they cannot be part of the main decision.
