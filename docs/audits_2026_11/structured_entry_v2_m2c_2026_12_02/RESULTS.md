# WO-M2c results: new reader claude-sonnet-5-5, 180 slots

OBSERVED: These results come from the runner at commit c66bb324810a82c97084636644b3dbe261aaf428. Preregistration 989f1b6 and the fixture pass 4842711 come before it, and so does the dry-run pass. The run went from 2026-12-02T21:10:45Z to 21:23:41Z at concurrency 1. The transport reported a total cost of USD 0.509 for the 180 attempts.

## Transport and retry

OBSERVED (`run/validity.json`, `run/call_log.json`):
- All 180 of 180 slots are accounted for.
- 180 attempts in total, and no retry fired. No error matched a fatal or transient rule.
- Terminal status: 162 SUCCESS, 18 ERROR_UNCLASSIFIED.
- All 18 errors are identical response-body errors: `code: max_tokens`, message "max_tokens reached", provider `retryable: false`. All of them are in arm S: 5 in run 1, 6 in run 2, 7 in run 3.
- Entries M2B-09, 13, 18, 25 and 27 failed in all three runs, M2B-16 in two and M2B-17 in one. No answer text is returned for these slots, so their outputs are null.
- Nonempty successes: U 90 of 90, S 72 of 90.
- The stop rule was not triggered. There were 18 transport-error slots, and the rule halts only above 18 (more than 10% of 180).

DERIVED: The 18 errors are length truncations of arm S at the preregistered 1600-token cap, made worse by the JSON-forced output wrapper. This transport reports truncation as a body error rather than a finish reason. The preregistration expected truncation to be unobservable except as an "explicit signal or an error", and it is observable here. The preregistered rules classify it as U1 UNCLASSIFIED, so it is not retried and it counts as a transport-error slot. The run sat exactly at the stop-rule threshold: one more would have halted it with nothing scored.

## Literal frozen-scorer verdict

OBSERVED (`run/scoring/results.json`, unchanged `frozen/v2/score.py`):
- Majority outcomes over 30 MAIN entries: U is CORRECT 26, WRONG 1, MISSING 3; S is CORRECT 24, WRONG 0, MISSING 6.
- b = 4, c = 6, exact two-sided p = 0.7539, S_wrong 0, U_wrong 1.
- The S quote-verify rate is 0.986.
- The literal decision is NOT ADOPTED.
- `--rescore` reproduced the complete result JSON in `verification/` without any reader call.

## Validity and interpretation

DERIVED: #103's inherited validity gate fails. S has 72 of 90 nonempty successes against a minimum of 86. If the 18 `max_tokens` errors are counted as length finishes, the gate also fails its zero-truncation condition. Following the preregistration, the literal verdict NOT ADOPTED is retained, and its scientific interpretation is VOID because the run was limited by the infrastructure (the output cap and wrapper). It is not a substantive finding that structured entry fails or succeeds with this reader. Six of the S MISSING majorities are caused by missing outputs, not by scored answers.

OBSERVED: There was no rerun, no change to the cap, prompt or scorer, and no dropped item.

## What would change the next protocol (PROPOSED, not applied here)

- Classify a provider `max_tokens` body error as TRUNCATED, a distinct terminal state that is not retried and not counted as a transport error.
- Choose the arm-S output cap from a non-held-out pilot before preregistration. Any such change is a new protocol, not a repair of this run.

VOID: served-model identity and build, the extract wrapper's prompt, whether the wrapper changes U and S differently, and provider caching.
