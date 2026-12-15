# Structured-entry test v2: pre-registration (registered 2026-11-30)

**Status: REGISTERED 2026-11-30.** The user approved the draft in the thread, with 30 items × 3 runs and the 6 v1 ERROR items as a separate stratum. This file, `items.json`, `candidates.json`, `sample_items.py`, `build_items.py`, `score.py`, `verifier.py` and `v1_parse.py` are committed before any reader output exists. After this commit the file is not edited, and deviations get dated notes in RESULTS.md.

## Frozen files (SHA-256 at registration)

| File | SHA-256 |
|---|---|
| verifier.py | 9c8f3b6ce40d1bd1108aff9038f022fe870ec781b1505be9bda30daeecea7656 |
| score.py | 57f24f1c1eb422ebd8bf3023e706857bd2529e734ca4d98ab4787a251e61e4cd |
| v1_parse.py | 3bad007d8f8fb51115a98fd51454914ecfbccf01addfa4e44f06f1da8808b4e8 |
| ../structured_entry/score.py (imported by v1_parse.py) | 0b0b0d812054a7a8f144e8f179971295f7f069d96b444372cd05d3dc8d92286a |
| sample_items.py | 290894e1ca270cd0fb17333007ec54bc280f7e4170277cf75bb7b8a9265c826c |
| build_items.py | f2c0d854ac09cd036ad654b0a1ab949b3f4fcfa6d76280fe0529b17e03b62545 |
| candidates.json | 2a94618b5262f03b5aecc8130011474168e45bf2222bf3b7ba146a775ba6e10b |
| items.json | f50e7cdc459afdef19d14cc4fe6ed137ffad129cb30f203cdad4fc2a46ff0139 |

## Changes from the merged draft, made before registration

1. **Size and strata, by user approval:** MAIN has 30 items × 2 arms × 3 runs. ERROR_V1 has 6 items × 2 × 3, scored and reported but not in the decision.
2. **WRONG rule:** the draft's "or a different number in the value slot" is dropped. Only arm S has a value slot, so that clause would have penalized S alone.
3. **Item procedure made concrete:**
   - The scope lexicon, value rule and exclusions are in `sample_items.py`.
   - The rejection codes R1-R5 and the measurands are in `build_items.py`, with a decision recorded for every candidate up to the last accepted one.
   - A check enforces that no measurand contains its item's value or scope words.
4. **Lexicon synonyms:** synonyms for prisoners, inmates, firms and corporations were added after reading the candidate sentences and before any reader output. The candidate set and order did not change (636 candidates; the seeded order depends only on the set).
5. **Scope keys:** each matched lexicon token is its own required group. Years form one group, any year accepted. Matching is a prefix match at a word start, not after "-" ("men" does not match "women"; "black" does not match "non-black").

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
- **Draw:** all candidates are sorted, then shuffled with `random.Random(20261201)`. Going down that order, each candidate is accepted or rejected by hand:
  - R1: not running text;
  - R2: the selected value is a citation, page or label;
  - R3: duplicate;
  - R4: the source already has 4 items;
  - R5: fragment.
  This continues until 30 are accepted. Result: 30 accepted from orders 0-78, 49 rejected (see `items.json`, `rejections`).
- **Per source:** richmond 4, chetty_qje 4, chetty_aer 4, ajca 4, bjs_p 3, bjs_j 3, pmc_iv 3, rsf 2, pager 1, pes 1, brennan 1.
- **Per item, written before any reader run:**
  - **measurand:** written by hand; a neutral topic phrase naming what is measured, without the item's value or scope words.
  - **Mechanical keys,** from the sentence (`make_keys`):
    - **key_value:** the first value with %, $ or a decimal point, else the first value;
    - **key_scope:** one group per matched lexicon token, plus the years;
    - **key_wrong:** the lexicon opposite of a matched token, when that opposite is absent from the sentence.
- I write the measurands. The keys are mechanical. The reader never sees either.
- **Known key flaws, visible at registration and not fixed, because the keys are mechanical:**
  - N02 (pager) requires the year 2002, which is a citation year in the sentence.
  - Some items require a generic population word ("firm", "defendant", "jail") that a correct answer may leave out.
  - Some values are methodological constants (a rounding unit, a size threshold), not findings.
  - These flaws affect both arms equally, except that S quotes tend to repeat source words.

## Reader and arms

- **Reader:** the fetch tool's extraction model, with the source URL, `cache_enabled=false`, in batches of at most 6 parallel calls.
- **U:** "Read this source. In one sentence, state what it finds about: {measurand}. Use only this source."
- **S:** the field form (value of the measurand, measure, groups with both sides of any comparison, sample, place, time, design), with a verbatim quote for each field.
- **k = 3 independent runs per arm per item:** MAIN 30 × 2 × 3 = 180 calls, ERROR_V1 6 × 2 × 3 = 36 calls. No reruns, and no prompt changes after any output is seen.

## Scoring (mechanical, `score.py`)

- **Per run:**
  - CORRECT: key_value present as a whole number, and every key_scope group present.
  - WRONG: not CORRECT, and a key_wrong token is present.
  - MISSING: otherwise. A failed or empty output is NO_OUTPUT, counted as MISSING in the majority.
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

## Run procedure

- **Calls:** one call per (item, arm, run), 216 in total.
- **Order:** for each run index 1-3, all items and both arms.
- **Settings:** batches of at most 6 parallel calls, `cache_enabled=false`.
- **Storage:** the raw returned text is stored in `outputs.json` as `{id: {U: [r1, r2, r3], S: [r1, r2, r3]}}`.
- **Failures:** a call that errors is retried once. If it fails again it is stored as null (NO_OUTPUT), and the failure is reported.
