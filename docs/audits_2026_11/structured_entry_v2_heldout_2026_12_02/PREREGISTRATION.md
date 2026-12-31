# Corrected structured-entry scorer: new held-out preregistration

Status: REGISTERED WHEN COMMITTED AND PUSHED, 2026-12-02. WO-A3. This file and every file in `FROZEN_SHA256.json` are frozen before any experimental reader output or held-out scoring. The first claim commit contained no experiment. The registration commit's full SHA and remote verification will be recorded in `run/RUN_STARTED.json`; results will be a separate later commit. After registration, no frozen file is edited. Any deviation is a dated addition in RESULTS.md. Original #99 remains open and unchanged.

## Question, null and decision

With one explicitly identified reader held fixed between arms, does structured entry with verified quotes carry the keyed value and scope more often than a one-sentence entry, using the corrected #99 scorer on new entries?

**Null H0:** on the intended item population, the probability that S is CORRECT and U is not is no greater than the reverse probability. The boundary null has equal discordant probabilities. No benefit of structure is assumed. The exact two-sided paired sign test evaluates that equality boundary; it is the original scorer's test, not an independence claim for the six source clusters.

For each item, take a strict majority of three run grades per arm; ties and failed/empty outputs count MISSING. Let b count S CORRECT/U not CORRECT, and c the reverse. WRONG counts are majority item grades. Apply the **unchanged corrected scorer's rules**, in priority order:

1. **REQUIRE** if b − c ≥ 5, exact two-sided sign-test p < .05, and S WRONG ≤ U WRONG.
2. **RECOMMEND** if REQUIRE does not hold, b > c, and S WRONG ≤ U WRONG.
3. **NOT ADOPTED** otherwise.

The work order's “whether RECOMMEND holds” will be answered both as the exact label and whether its weaker directional/non-increased-WRONG condition holds. REQUIRE would exceed that weaker condition. RECOMMEND is an operational label, not statistical rejection of H0 at .05. No repository policy, flag, adoption or merge follows automatically from this test.

## Frozen corrected implementation

The original #99 head is `49d9cc738892b692a7af14f3b8c88338fc545520`. `frozen/v2/score.py` is an exact copy of its corrected scorer, SHA-256 `486abdd4971efc5d3dcb24af7f0c5bc24f829c690b7249a6c5ac30e616a5ddb1`. Its `strip_other_values` correction cuts the answer at the other_values slot before parsing; that slot is never scored. No scoring, matching, parser, verifier, majority, threshold or test rule is modified.

The exact verifier, parser, old sampling/key functions and v1 score.py import are copied from that same commit. The dependency layout `frozen/v2/v1_parse.py` → `frozen/structured_entry/score.py` is preserved. Every dependency's SHA-256 is in `FROZEN_SHA256.json`. The v1 scorer supplies parsing only; the corrected v2 scorer supplies every experimental score. New runner and item construction scripts are separately frozen.

CORRECT requires every whole-number key and every alternative-group lexical scope key. If not CORRECT, an opposite token from key_wrong produces WRONG; otherwise MISSING. U is scored on its whole sentence. S is scored on joined field values and quotes only where the quote verifies against the frozen source. The verifier checks word occurrence, not entailment or whether the value is supported by its quote. There is no new semantic adjudication or score override.

## Held-out corpus and exclusion

MAIN has **30 new entries × 2 arms × 3 runs = 180 planned reader calls**. There is no ERROR_V1 stratum: those six previously used entries are deliberately excluded. No replacement, enlargement, early outcome-based stopping or second confirmatory sample is allowed.

The pool comprises six official BLS release narratives: foreign-born workers 2025, union membership 2025, disability 2025, weekly earnings third quarter 2026, work experience 2024, and family employment 2025. `sources.json` gives the exact URL, saved snapshot and narrative hash. Five entries are accepted per source. These are new sources as well as new entries, not unused sentences from the old research papers. This domain/layout change is deliberate and limits comparison with #99.

Acquisition used Manus fetch's saved full Markdown files. `source_snapshots/` preserves those exact tool-delivered files, not original HTTP/HTML bytes. `sources/` contains the first complete fenced release narrative from each snapshot, with trailing whitespace at the end of the block stripped and one newline appended. No technical note, numeric table, web navigation or later source refresh is supplied to the reader. The full-page work-experience release says 2024; the separately inspected nr0 page returned an older 2023 release. The frozen full-page 2024 narrative is the source used here. Source acquisition is not an arm's experimental reader call.

`exclusion/` freezes original v1/v2 items, v2 development generator/results, original sampling source list, and read-depth results from #99's pinned tree. #97 was merged at `9b54614b1769638a93d8a16e0b8c25f0d4b0b131`; #98 at `aaf5e1f1479ea777af8815eda04883f5483d52c7`. The v1 items used for the #98 verifier development and original #99 entries are excluded. None of the six BLS URLs occurs in the prior source pool. The builder excludes any candidate with an eight-token contiguous overlap with the frozen prior artifacts. `EXCLUSION_CHECK.json` records the result. This is audit-level held-out status, not proof that BLS text is absent from model pretraining.

## Sampling, keys and measurands

`build_items.py` reproduces the complete candidate pool, seeded order, acceptance and 30 entries without a reader or experimental scorer. It imports the original `sentences`, `values`, `matched` and `make_keys` functions unchanged. For candidate generation only, it starts at the first substantive paragraph after the title/contact header and removes the boxed shutdown notice. The reader still sees the complete frozen narrative, including the notice. It then applies the original 12–60-word sentence rule, numeric/scope/reference filters and prior-artifact overlap exclusion. Candidates are sorted by source and sentence then shuffled with `random.Random(20261202)`.

Acceptance follows that order: reject fragments ending in “the u.s.” or carrying the preceding “presented separately.)” fragment; reject duplicate source/value/scope signatures; accept until each source has five entries, marking all later candidates R_CAP. `candidates.json` records every status. These fragment exclusions were chosen before any reader outputs. No item was selected or rejected for observed arm performance.

Keys are the original mechanical keys, not hand-corrected answer labels. The first percent/dollar/decimal value is preferred; otherwise the first eligible number. Every matched scope token becomes its own alternative group; years form one group. Permanent IDs are `A3-` plus the first eight hex digits of SHA-256 of URL + newline + normalized candidate sentence. `items.json` fixes them; no renumbering is permitted.

The investigator wrote neutral topic phrases before any outputs. They contain neither the item's keyed number nor its scope alternatives; the builder asserts this. The reader sees the measurand and full source only, never the selected sentence, keys, candidate order, IDs, past outputs, null or decision rule. Some phrases intentionally ask a broad topic because supplying keyed scope would leak the answer.

## Fixed reader and exact arms

**Experimental reader:** Manus sandbox OpenAI-compatible proxy model ID `gpt-6.1-sol`, reasoning effort `high`, max_completion_tokens 2400 for both arms. The pre-run live catalog is saved in `model_catalog.json`. It rates this model top in instruction following and factual accuracy, the decisive extraction dimensions. No model/effort/prompt pilot is run on held-out entries. The original #99 fetch extraction model identity is unknown; this is a changed reader and a held-out replication, not an exact original-reader reproduction.

Each call is independent and stateless, with no system message, history, tools, schema-constrained response, temperature, top_p or seed. The latter sampling parameters are omitted because the selected model does not support temperature/top_p. The user message is the exact `PROMPT_U` or `PROMPT_S` string from the frozen scorer, formatted with the fixed measurand, followed by `\n\nSOURCE TEXT:\n` and the complete frozen narrative. This exact concatenation is frozen in run_experiment.py. U requests one sentence; S requests the seven fields and quotes plus unscored other_values. Neither arm receives extra formatting instructions.

No client cache or output reuse is used. Provider-side prompt caching is not exposed or controllable; no claim of cache-disabled provider behavior is made. Repeated runs may be correlated even without shared conversation context.

## Order, failures, stopping and storage

Submission order is run index 1–3, items in frozen selected order, both arms. Odd-numbered runs submit U then S; the second submits S then U. At most six calls are in flight. Actual request/response timestamps and a frozen call plan are saved, because parallel completion order may differ.

OpenAI Python SDK 3.42.1 is installed; the environment's Python version is captured at run start. SDK automatic retries are disabled. One explicit retry is allowed only for transport/timeouts or HTTP 408/409/429/5xx, with a two-second wait. A successful empty output is not retried. Non-transient failures, missing-choice responses or two failed attempts are saved as null and counted MISSING. There is no model substitution, extra quota, selective regeneration, post-output budget adjustment or corrected output. All 180 slots are attempted; terminal errors are reported, not silently repaired. The runner refuses an existing run directory.

Before starting, the runner verifies each frozen file both locally and in the supplied registration commit, verifies HEAD equals that commit, and verifies the current remote branch points to it. Only then does it create RUN_STARTED.json and issue calls. Raw provider responses, each request's SHA-256, attempts, timestamps, returned model identity, finish reason and usage are retained. Credentials and environment secret values are never saved. Outputs use the scorer's `{id: {U: [r1,r2,r3], S: [r1,r2,r3]}}` shape.

After reader completion, run the exact corrected scorer once against those outputs and the frozen texts, retaining results.json and its printed summary. Built-in scorer/verifier selftests may run after registration, without changing the frozen implementation. Results and provenance are a separate commit. No scorer selftest, held-out scoring or experimental reader run has occurred before this registration.

## Secondary reports and known limits

Report raw and majority grades, b, c, exact p, WRONG totals, quote verification rate, run agreement, all failures/truncations and per-source correct totals. No secondary finding changes the registered decision. Hand semantic regrading and new verifier development are outside this work order.

Thirty sentences from six sources are not 30 independent source draws. The original sign-test p is unadjusted for source clustering; there is no generalization guarantee. BLS prose is easier to quote than the original PDFs/tables, and the model is different. Lexical grading can favor S because quotes repeat keyed wording, while accurate U paraphrases may score MISSING. Conversely, S can lose a field on quote verification. Mechanical keys do not ensure correct relationships between the numbers and groups, and nativity/disability distinctions are not comprehensively represented in the old lexicon. Some keys are method/sample counts, a lower age bound, or an annual change rather than a headline level. Scope/year tokens can be redundant or absent from an otherwise adequate answer. These limitations are visible before outputs and will not be fixed after seeing results.

Agent: Manus. Committing-agent model: unknown. Experimental-reader model: gpt-6.1-sol, high. Session: https://manus.im/app/7CHpscabHrc1asY69WMNwg. Based-on main: `b7132c3b0b23f70830f7cf09cf81c08fb6003949`. This new audit does not amend #99 or change adoption rules. The owner's decision remains open.
