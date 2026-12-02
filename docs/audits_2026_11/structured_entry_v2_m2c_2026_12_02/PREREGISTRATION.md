# WO-M2c: new-reader preregistration (corrected scorer, #103 items)

PROPOSED: This file, `config.json`, `retry_policy.py`, `run_experiment.py`, `tests/test_retry_fixtures.py`, the byte-identical copies listed below and `provenance/` form the preregistration commit. It is the first commit in this folder and is made before any experimental reader call. Nothing in it changes after a reader call. Results go in later commits. Amendments would need a new protocol.

OBSERVED: Work order WO-M2c (Perplexity), handed over from Manus, relayed by the user. This folder is new. It does not edit TAF #103 (branch `manus/audit/taf99-fresh-prereg-m2b-20261202`, head 7553e58), its preregistration `11d1867ce5a911d4e72bcafe673850d98ef25217`, TAF #102 or #99.

## Reader substitution

OBSERVED: Reader is model id `claude-sonnet-5-5`, called by the operator Perplexity Computer (perplexity.ai, cloud sandbox session) through the platform command `pplx llm extract`, one JSONL line per invocation. #103's reader was `gpt-6-luna` through Manus's OpenAI-compatible proxy. This is a new-reader test of the corrected scorer, not a replication of #103 or #99.

OBSERVED: The id is the requested string. The transport returns no served-model id, build or finish reason, so those stay VOID. `provenance/model_probe.json` records which ids the platform accepted. Of the ids tried, only `gpt-6-luna` and the `claude-*-5-5` ids were accepted, and `gpt-6-luna` is excluded because it was #103's reader. The committing agent reports itself as claude-opus-5-5. The reader is a different model from the same vendor family. That proximity is disclosed, not controlled.

OBSERVED: Transport differences from #103, all fixed here before any call:
- No chat roles. The instruction is #103's exact `system_prompt` plus one fixed sentence (config `reader.instruction_suffix`) that names the input field and asks for the complete answer text in field `answer`.
- The input is `{"reader_input": source_prefix + full frozen source + source_suffix + exact #103 arm prompt}`.
- Output is forced through the JSON schema `{answer: string}`. The scored text is `answer`, verbatim.
- `max_tokens` is 1600 (the same cap as #103). The timeout is 180 s. Reasoning effort cannot be set (VOID).
- The extract wrapper's own hidden prompt is VOID. It could interact with the U and S arms differently, which is a disclosed confound for comparisons with #103.

OBSERVED: Pre-registration probes contained no measurand, key, arm prompt or scoring request. `provenance/transport_probe_sonnet.json` holds the longest source (hsgec) with the neutral task "Reply with exactly TRANSPORT_OK and nothing else.". It returned `TRANSPORT_OK` in 1.52 s at a cost of USD 0.0047. `provenance/model_probe.json` covers the model-id availability probes.

## Inherited unchanged from #103

OBSERVED: `provenance/m2b_NULL_at_11d1867.md` is #103's NULL.md exactly as committed at 11d1867 (sha256 2bbe5584f54079ac4f9346e4c5119dd9a34aa639c54522bec0e3b0f557ab6566). Its null and decision rule, the 30 entries, keys, measurands, `system_prompt`, `prompt_u`, `prompt_s`, `source_prefix`, `source_suffix`, `runs_per_arm` = 3, blinding and `validity_rule` apply unchanged. The runner reads them from that file and verifies the hash.

OBSERVED: Byte-identical copies from #103 at 7553e58 (sha256):
- `items.json` 21600bd8976064336140e4bbc4cf9932eea77d1510bcbb57a113452d4bf471d9
- `sources.json` 99fcd061bcebf675cfcbdb2b41e3e65a0f6141d046422de1cfefaf76da58b478
- `sources/tenure.txt` 70a291c6c0117a789e768766172b719c1c6493863dd767cdcbe53334195c087d
- `sources/youth.txt` 9d46991e20b08c21a430bf966198570b7b5a75818f338110b1e8d9df1f38f91c
- `sources/hsgec.txt` 29c92c88bf0a9753d82d72da0a52a8c1778c8ba4c516ac594e9166ad3915969c
- `frozen/v2/score.py` 486abdd4971efc5d3dcb24af7f0c5bc24f829c690b7249a6c5ac30e616a5ddb1 (the frozen scorer, unchanged)
- `frozen/v2/verifier.py` 9c8f3b6ce40d1bd1108aff9038f022fe870ec781b1505be9bda30daeecea7656
- `frozen/v2/v1_parse.py` 3bad007d8f8fb51115a98fd51454914ecfbccf01addfa4e44f06f1da8808b4e8
- `frozen/v2/sample_items.py` 290894e1ca270cd0fb17333007ec54bc280f7e4170277cf75bb7b8a9265c826c
- `frozen/structured_entry/score.py` 0b0b0d812054a7a8f144e8f179971295f7f069d96b444372cd05d3dc8d92286a

These match the `frozen_sha256` and source hashes in #103's NULL.md; `run_experiment.py --check` asserts it. #103's selection-provenance records are not copied. The selection was already verified in #103 and is not repeated here.

## Call order and concurrency

PROPOSED: 180 slots. For run index 1, 2, 3, traverse the frozen item order, then arm U, then arm S, exactly as #103. Each slot is a fresh, independent invocation with no history. Concurrency is 1 (config `concurrency`): one invocation at a time, sequentially.

DERIVED (reason for concurrency 1): in #103, 166 of 180 first attempts were rejected in the response body with `llm_concurrency_limit` / "LLM concurrent request limit exceeded" at `workers: 6`. In WO-A3 (TAF #102) `budget_replication`, 170 of 180 were rejected the same way. See the dated note `docs/audits_2026_11/structured_entry_v2_m2b_2026_12_02_RETRY_NOTE_2026-12-02.md` (TAF #104). VOID: whether this transport has the same concurrency ceiling. Concurrency 1 removes self-inflicted concurrency regardless.

## Retry policy (config `retry_policy`, code `retry_policy.py`)

PROPOSED: The retry allowance is read from config: `max_retries` = 1, so at most 2 attempts per slot. Nothing is hard-coded. Every attempt is kept as its own raw file.

PROPOSED: Backoff before the retry is 30 seconds (`backoff_seconds`). Growth `backoff_multiplier` 2 is capped at `backoff_max_seconds` 60; with `max_retries` = 1 only the 30 s value is used.

PROPOSED: Classification order. The first matching rule wins and fatal rules come before transient ones:
- F1: HTTP status 400/401/403/404 → FATAL_STOP.
- F2: provider code `auth` → FATAL_STOP. The platform returns this for "model not allowed".
- F3: code+message contains budget, insufficient, unsupported, unauthorized, invalid session, blocked, not ready or not allowed → FATAL_STOP.
- T1: HTTP 408/409/429 or ≥500 → RETRYABLE.
- T2: exception type TimeoutExpired, APITimeoutError, APIConnectionError or ConnectionError → RETRYABLE.
- T3: code+message (lowercased) contains "concurren", "limit", "timeout", "temporar" or "overload" → RETRYABLE. "concurren" and "limit" are required by the work order.
- T4: the provider's own `retryable: true` → RETRYABLE.
- S1/S2/S3: a successful response that is nonempty, empty or explicitly truncated → NO_RETRY (SUCCESS, EMPTY, TRUNCATED).
- U1: any other error → UNCLASSIFIED. It is not retried and not treated as fatal or permanent, and it is preserved for review.

OBSERVED: #103's token "server" is deliberately absent. On this platform `code: server` was returned for a deterministic schema error with `retryable: false` (`provenance/model_probe.json`).

PROPOSED: A fatal error sets a global stop. Remaining slots become SKIPPED_STOP. A retry pending when the stop is set becomes RETRY_SUPPRESSED_FATAL_STOP, recording the triggering slot and the suppressed (slot, attempt).

PROPOSED: Each attempt record holds the section-20 fields of the GPT-6.2 review (JinnZ2 ad93703):
- provider error code and message;
- error representation (body, exception or null on success) and HTTP status (VOID when not exposed);
- provider retryable flag and exception type;
- fatal, transient, classification, rule id, matched token or code;
- retry eligibility, retry decision, suppression reason;
- attempt number, remaining allowance, configured max_retries, configured concurrency;
- backoff before and after this attempt, global stop state;
- output, finish reason, injected flag, raw transport stdout/stderr.

## Fixtures before any reader call

PROPOSED: `python3 run_experiment.py --fixtures` runs RT-01..RT-10 as defined in section 19 of the GPT-6.2 review, plus RT-03b and RT-P (parser checks on probe-observed stdout shapes). The fixtures use synthetic transports and make no reader call. The fixture output is committed as `fixtures_result.txt`, and the runner refuses `--dry-run`/`--run` unless that file ends in OK and the folder is committed and clean.

## Dry run (10 real calls) before the 180-slot run

PROPOSED: `--dry-run` writes `dry_run/` and is never scored.
- 10 real reader calls with the neutral task "Reply with exactly TRANSPORT_OK and nothing else.", the real system prompt, the real transport and a full frozen source rotated tenure/youth/hsgec. There is no measurand, key or arm prompt, so held-out entries are not previewed.
- Dry slot 0, attempt 1, is replaced by an injected copy of the RT-01 error (`llm_concurrency_limit`, "LLM concurrent request limit exceeded"), marked `injected: true`. No call is made for that attempt. Its retry goes through the same code path as the main run.
- The dry run passes only if all of these hold:
  - the injected attempt is classified RETRYABLE by T3_TOKEN "concurren", with decision RETRY;
  - an observed backoff of at least 30 s precedes attempt 2;
  - attempt 2 is a real call and is recorded;
  - there is no FATAL_STOP;
  - at most 1 of the 10 dry slots ends in a transport error;
  - all 10 slots are accounted for.
- If the dry run fails, the 180-slot run is not started and the failure is reported.

## Stop rule and validity

PROPOSED: A transport-error slot is one whose terminal status is ERROR_RETRY_EXHAUSTED, ERROR_UNCLASSIFIED, ERROR_FATAL or RETRY_SUPPRESSED_FATAL_STOP. If more than 10% of the 180 planned slots end that way (more than 18, so at the 19th), generation halts immediately, nothing is scored and the run is reported VOID. A fatal stop is also scored as nothing and reported VOID. Every attempted slot's raw records are kept either way.

PROPOSED: If there is no halt, the frozen scorer runs once on `run/outputs.json`, giving the literal verdict and #103's validity gate unchanged:
- all 180 slots accounted for;
- hashes match;
- at least 86 of 90 nonempty successes in each arm;
- zero length-truncated responses.
DERIVED: this transport exposes no finish reason, so truncation is observable only as an explicit signal or an error. `length_finishes_observed` is reported with that limit, and true truncation counts stay VOID. If the gate fails, the literal verdict is kept and its interpretation is VOID. After any experimental output is seen, there is no rerun, no scorer change, no dropped item and no prompt, model or cap change.

## Limits

DERIVED: A new reader, a new transport with a hidden extraction wrapper, JSON-forced output and an unset reasoning effort all limit comparability with #103 and #99. The lexical-key, three-source and correlated-output limits stated in #103's NULL.md carry over. A RECOMMEND here would not validate #99's reader or any policy. VOID: provider caching and determinism, served-model identity, and whether the extract wrapper fans one invocation into several model calls.

FALSIFIER of protocol adherence: any changed frozen hash, a reader call before this commit (other than the disclosed transport and model probes), a missing raw attempt, a scored halted run, or any score change after output.
