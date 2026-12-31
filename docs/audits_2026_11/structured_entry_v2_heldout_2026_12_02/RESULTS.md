# WO-A3: first registered attempt — admission failure

**Operational label: NOT ADOPTED. Substantive comparison: NOT EVALUABLE.** All 180 planned calls were rejected before generation by the proxy's single-call budget check. This is not evidence against structured entry and does not establish whether the previous RECOMMEND result replicates.

The new preregistration was committed at `d87b65749f7771e01b816f5f3bf0592c963f9348`, timestamp 2026-12-02T19:55:27Z, and the identical remote SHA was verified at 19:55:29Z. The pre-run draft comment is https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/102#issuecomment-7356940884. The runner independently re-verified that remote head before recording its start at **19:55:39.262095Z**. It finished at 19:55:40.518841Z. No arm answer was produced; no frozen registration file was modified.

## Observed failure and registered scoring

The raw proxy responses in `run/raw/` all have code `llm_single_call_budget_exceeded`, no choices, no returned model identity and no token usage. The per-call maximum was 50 credits; required worst-case credits ranged from 135 to 235 across the frozen requests. The runner treated each no-choice response as a terminal failure and did not retry or change model/cap. All 180 slots were attempted exactly once. No reader content was seen.

The exact corrected scorer counted all three failed runs as MISSING for every item in each arm: U CORRECT 0/30, S CORRECT 0/30, both MISSING 30/30, both WRONG 0/30. Thus b = 0, c = 0, exact two-sided p = 1, and the literal decision is NOT ADOPTED. The weaker RECOMMEND condition does not hold numerically. The 30/30 run-agreement count and quote verification rate 0 are artifacts of missing data, not reliability estimates.

Every source has U CORRECT 0/5 and S CORRECT 0/5 because every call failed admission. There are no generated answers to assess for truncation or quote quality. `run/outputs.json`, `run/calls.jsonl`, `run/call_plan.json`, `run/RUN_STARTED.json`, `run/RUN_COMPLETED.json`, `run/results.json` and the 180 raw errors preserve the entire attempt.

After registration, the frozen scorer selftest passed 17/17 and verifier selftest passed 18/18. The organization fallback preflight passed G1/G3/G5; G4 was NOT_CONFIGURED. These checks do not repair or validate the failed model run. Original #99 remains open and unchanged at `49d9cc738892b692a7af14f3b8c88338fc545520`.

## Dated technical recovery proposal, not a silent rerun

2026-12-02: preserve this attempt exactly. To obtain actual answers, a **separate new preregistration** will be committed before a second run in `budget_replication/`. It will use the budget-compatible `gpt-6-luna` reader at high effort, with the same frozen items, complete source narratives, prompts, corrected scorer, decision thresholds and 2400-token cap. The original gpt-6.1-sol attempt stays failed and is not replaced or pooled. The live catalog rates Luna middle, not top, in instruction following/factual accuracy; this is a changed experimental subject and limits generalization. Its outputs are measured, not trusted as authoritative extracted facts.

This recovery is selected on observed infrastructure admission errors, not on scored answers or arm performance: neither arm generated an answer. The 30 entries remain unused by #97/#98/#99. A generic unrelated “Return exactly OK” transport check succeeded for Luna; its request/response is saved with the second registration and is not a held-out pilot. No source-reader call on the second reader occurs before that separate registration. All new results will be reported separately, including any failure, without tuning.

Agent: Manus; committing model unknown. Session: https://manus.im/app/7CHpscabHrc1asY69WMNwg. No merge or adoption decision is made.
