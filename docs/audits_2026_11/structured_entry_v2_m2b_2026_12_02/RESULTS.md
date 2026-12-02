# WO-M2b — results: literal NOT ADOPTED; comparison inconclusive

DERIVED: The unchanged corrected #99 scorer returns **NOT ADOPTED**, not RECOMMEND: b=0, c=1, exact two-sided p=1.0, S WRONG=0, U WRONG=0. **Whether RECOMMEND holds scientifically remains VOID / inconclusive**, because the preregistered validity gate fails. This is not valid evidence that structured entry is worse or that the original #99 recommendation is false.

## Observed execution and validity

OBSERVED: All 180 planned (30 new MAIN entries × 2 arms × 3 runs) slots were attempted and recorded. Only 14 returned nonempty successful text: U 6/90 and S 8/90. The other 166 returned the proxy error `llm_concurrency_limit` with message `LLM concurrent request limit exceeded`. No response finished due to length. The registered gate required at least 86/90 successes in each arm, matching hashes, all slots accounted for, and zero length truncations; it fails on success coverage.

OBSERVED: Each of the 180 slots has one raw attempt, complete request, timestamped returned response/error, and ordered call-log record. All raw texts and nulls are preserved in [run/outputs.json](run/outputs.json); complete attempts are in [run/raw/](run/raw/); ordering, terminal states, requested/returned model fields, and usage are in [run/call_log.json](run/call_log.json). Nothing was substituted for missing output. The captured model identifier on successful responses is `gpt-6-luna`; hidden build and provider-internal cache/independence remain VOID.

OBSERVED: Run started 2026-12-02T20:19:34.234566+00:00 and ended 2026-12-02T20:19:48.255381+00:00, with preregistration `11d1867ce5a911d4e72bcafe673850d98ef25217` and committed runner `0295e7d123108abbe232dc48116f77ef5a0687a8`. The runner recorded its code hash and all frozen input hashes before generation in [run/manifest.json](run/manifest.json). The committing agent's model remains unknown and is not inferred from this reader identifier.

## Runner deviation, recorded without repair

OBSERVED: The preregistered retry rule allowed one retry for transient transport/rate-limit/5xx errors, with client automatic retries disabled. The committed runner's transient classifier matched words such as `rate`, `timeout`, `server`, and `overload`, but did not match `llm_concurrency_limit` / `concurrent request limit`. It therefore treated all 166 concurrency-limit rejections as nontransient and did **not** make their second attempt. This is a retry-classification implementation deviation, not merely a reader omission. The raw response bodies establish the exact error, rather than a guessed HTTP status or provider limit value.

DERIVED: A single successful transport probe did not establish that six concurrent requests would be accepted under the shared proxy's runtime limit. The actual maximum concurrency available to this account at the time is VOID. The missing automatic backoff and unhandled concurrency code made this run unsuitable for comparing the arms. There are no missing raw slots, but many missing generated answers.

OBSERVED: After seeing outputs, no model, token cap, prompts, items, frozen scorer, parser, verifier, concurrency setting, or runner code was changed. No second experimental run or selective quality rerun was performed. The frozen scorer is still byte-identical to corrected #99; output absence is counted MISSING as it specifies. Existing #99 and #102 are not changed or merged.

PROPOSED: A valid follow-up would require a separately committed new NULL on untouched entries, explicit handling/backoff for concurrency-limit responses, and a demonstrated transport concurrency before reader generation. It must preserve this failed run, not overwrite it or turn a post-output repair into preregistered evidence. That is a new experiment beyond this completed registered run.

## Literal mechanical scoring

DERIVED: MAIN U has 1 CORRECT and 29 MISSING majority outcomes; MAIN S has 0 CORRECT and 30 MISSING. Neither has a WRONG majority. Thus b=0, c=1 and the literal rule yields NOT ADOPTED. M2B-18 is the sole U CORRECT majority, from two successful U calls and one NO_OUTPUT; its three S calls are NO_OUTPUT. These counts are dominated by infrastructure omissions, not paired completed-reader evidence.

DERIVED: The scorer's quote-verification rate is 1.0 over the filled fields in the eight successful S outputs only. It is not a 180-call completion/accuracy rate. Run-agreement counts include repeated missing outputs and are not repeatability evidence. The ERROR_V1 section in the unchanged scorer is empty because this fresh test intentionally reused no old ERROR_V1 entry.

OBSERVED: The per-entry raw strings/nulls are retained unchanged. The following table transcribes the frozen scorer's per-call labels and majority results; NO_OUTPUT is not silently collapsed in this table. No hand-read or semantic rescore of the 14 responses changes these labels, and GPT's later blind review has not been performed.

| Entry | Source | U run 1 / 2 / 3 | S run 1 / 2 / 3 | U majority | S majority |
|---|---|---|---|---|---|
| M2B-01 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | CORRECT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-02 | youth | CORRECT / NO_OUTPUT / NO_OUTPUT | CORRECT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-03 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | CORRECT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-04 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-05 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-06 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-07 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-08 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-09 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-10 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-11 | hsgec | MISSING / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-12 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-13 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-14 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-15 | tenure | NO_OUTPUT / CORRECT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / CORRECT | MISSING | MISSING |
| M2B-16 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-17 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / CORRECT / NO_OUTPUT | MISSING | MISSING |
| M2B-18 | hsgec | CORRECT / CORRECT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | CORRECT | MISSING |
| M2B-19 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-20 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-21 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-22 | hsgec | NO_OUTPUT / CORRECT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-23 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-24 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / CORRECT / NO_OUTPUT | MISSING | MISSING |
| M2B-25 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-26 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | CORRECT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-27 | tenure | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-28 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / CORRECT / NO_OUTPUT | MISSING | MISSING |
| M2B-29 | hsgec | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |
| M2B-30 | youth | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | NO_OUTPUT / NO_OUTPUT / NO_OUTPUT | MISSING | MISSING |

## Checks and unchanged scope

OBSERVED: Input verification reproduced the 58-candidate pool, seed-20261202 selection, 30 frozen entries, all acceptance/rejection decisions, mechanical keys, and zero selected 8-word overlap with #97/#98/#99/#102 entry/development/candidate records. The three source URLs are disjoint from those prior source sets. NULL.md remains byte-for-byte identical to the first commit, SHA-256 `2bbe5584f54079ac4f9346e4c5119dd9a34aa639c54522bec0e3b0f557ab6566`.

OBSERVED: Before generation, corrected scorer selftest 17/17 and verifier selftest 18/18 passed; staged chat-paste and whitespace checks passed. Central fallback preflight on preregistration and runner heads returned PASS, G1/G3/G5 PASS and G4 NOT_CONFIGURED. Result-only deterministic reproduction and final-head preflight/CI are recorded in the draft PR body after resync, without new reader calls.

OBSERVED: Only the new `structured_entry_v2_m2b_2026_12_02/` folder is written. No MeasurementRoot, DRT, PRT, PGL, repository instructions, original study record, or default branch was changed. TAF lacks its own `tools/agent_preflight.py`; the unchanged JinnZ2/JinnZ2 tool is used as the fallback. No full TAF test suite or independent source-population validation was run, and no merge was attempted.

DERIVED: Even without the infrastructure failure, this is a new API reader rather than the original Perplexity fetch extractor, and a three-source narrative domain with correlated/related entries. The inherited lexical/co-occurrence scoring and source-clustering limitations in NULL.md remain. This run does not validate the original reader, all domains, or enforcement of any recommended format.

OBSERVED: Agent: Manus. Model: unknown. Session: vwpmtyqajgx5aCVZj4xbG5. Based-on: b7132c3b0b23f70830f7cf09cf81c08fb6003949. Relayed-from: claude (claude-opus-5-5), work order at 681726b, supplied by the user. Original #99 remains open and unchanged. Unknowns remain VOID.
