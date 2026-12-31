# WO-A3: separately registered budget-compatible replication

Status: REGISTERED WHEN COMMITTED AND PUSHED, 2026-12-02. This is a new technical-recovery protocol, not an edit, replacement, rerun or pooled analysis of the first registered attempt. Its registration commit must be pushed and remote-verified before any source-reader call under this protocol. Results are committed later in this subdirectory.

## What happened before this registration

The first registration is `d87b65749f7771e01b816f5f3bf0592c963f9348`; its failed outcome is preserved in `f605aa0f7d6c9c9f465f53530950965d57c80c3b`. All 180 gpt-6.1-sol requests were rejected at admission with `llm_single_call_budget_exceeded`, before generation. There were no choices, token usages or reader answers. The exact scorer returns the literal NOT ADOPTED label with 30/30 MISSING in each arm; that is not evidence about arm performance. No answer-informed item, key, prompt or model tuning has occurred.

A generic unrelated transport check on the budget-compatible reader returned “OK”; `transport_check.json` preserves its complete request/response. It did not contain a BLS source, held-out item, experimental prompt, scoring key or performance test. There has been no held-out pilot on the new reader. The same 30 entries remain absent from #97/#98/#99; the earlier attempted calls revealed no content. The new reader is chosen solely to fit the documented per-call budget.

## Question and null

With one identified reader fixed between arms, does structured entry with verified quotes carry the mechanically keyed value and scope more often than one-sentence entry on the frozen source-disjoint corpus?

**H0:** P(S CORRECT and U not CORRECT) ≤ P(U CORRECT and S not CORRECT). The equality boundary is evaluated by the unchanged scorer's exact two-sided sign test. This unadjusted test is not a claim of independence between sentences sharing one source.

Take a strict majority of three grades per arm per item, with ties and failed/empty runs MISSING. Let b be S CORRECT/U not, c the reverse. The exact unchanged priority rule is:

1. REQUIRE if b − c ≥ 5, exact two-sided p < .05 and S WRONG ≤ U WRONG.
2. Otherwise RECOMMEND if b > c and S WRONG ≤ U WRONG.
3. Otherwise NOT ADOPTED.

The exact label and the weaker RECOMMEND predicate will both be reported. The RECOMMEND label is directional/non-increased-WRONG evidence, not a .05 rejection of H0. No automatic adoption or policy change is authorized by a label. If admission/generation failures again prevent comparison, report that, not a reader-performance conclusion.

## Immutable common study materials

Use **exactly the same 30 items × 2 arms × 3 runs = 180 planned calls**, `../items.json`, all six complete frozen narrative sources, exact prompts from the corrected scorer, original neutral measurands, keys, source/entry exclusions and pre-output seeded draw. No entries from #97/#98/#99 or prior ERROR_V1 are reused. The held-out check is `../EXCLUSION_CHECK.json`; source URLs and hashes are `../sources.json`. Sample, source, dependency and key construction details are those frozen in `../PREREGISTRATION.md`, which is retained unchanged and hash-pinned here. The exception is the earlier protocol's model and its ban on within-protocol recovery: that attempt ended and is not resumed. This is an explicitly separate protocol fixed before any new source-reader outputs.

The scorer remains byte-identical to original #99 head `49d9cc738892b692a7af14f3b8c88338fc545520`, corrected score.py SHA-256 `486abdd4971efc5d3dcb24af7f0c5bc24f829c690b7249a6c5ac30e616a5ddb1`. Its corrected other_values exclusion, parser, quote verifier, lexical/number rules, majority, sign test and decision thresholds are unchanged. Arm S is scored on only quote-verified fields; arm U on its whole sentence. No semantic regrading or score override is allowed.

`FROZEN_SHA256.json` lists hashes relative to the parent study directory. It freezes every original registration material plus the first failed-outcome report, this new protocol, runner and generic transport check. The second runner verifies every local hash against its committed bytes and verifies HEAD and remote branch equal the supplied new registration SHA before calling the reader. It writes to `budget_replication/run/`, refusing any pre-existing run directory. Original run files and registrations are never overwritten.

## Fixed new reader and call contract

**Reader: gpt-6-luna**, reasoning effort **high**, max_completion_tokens **2400**, identical for both arms. The same saved pre-run live catalog rates it middle in instruction following/factual accuracy and bottom in reasoning, unlike the first reader's top ratings. That lower capability is explicitly accepted as the experimental subject, not as a reliable source of extracted facts. The fixed scorer measures its outputs; neither raw output nor the resulting lexical grade is silently accepted as truth. This tests the form for this reader, not every model or the original unknown fetch-tool extraction reader.

The exact user message is the unchanged PROMPT_U or PROMPT_S formatted with the fixed measurand, then `\n\nSOURCE TEXT:\n`, then the complete frozen source narrative. There is no system message, conversation history, schema constraint, tool, answer key, candidate sentence, ID, source-pool order or other arm output in the request. Temperature/top_p/seed are omitted; no client output caching or reuse occurs. Provider-side caching is not exposed/controlled. The only API change from the failed attempt is model ID; the output cap, effort, messages and inputs are unchanged.

Use OpenAI Python SDK 3.42.1 with automatic retries disabled, six workers maximum and the identical frozen submission order: runs 1–3; items in selected order; U,S for runs 1 and 3 and S,U for run 2. One explicit retry only for transport/timeouts/HTTP 408,409,429,5xx, after two seconds. A successful empty response or non-transient error is not retried. No choice/error is saved as null; null counts MISSING. All 180 slots are attempted; no extra experimental call is allowed for a failing slot beyond that retry, no alternate reader, no per-item source shortening, no post-output cap changes and no regeneration.

Do not stop for a desired result, extend the sample, retune, or pool with the failed first attempt. Store raw responses, request hashes, actual timestamps, reported model identity, finish reason, usage and all errors. A raw response truncated by the fixed cap is retained as-is and disclosed. Score once after completion against the exact frozen sources. Run-start and completion metadata record the new preregistration SHA; results are a later separate commit.

## Secondary reporting and scope

Report majority and per-run grades, b/c/p/WRONG, quote verification rate, run agreement, per-source correct totals, every failure/truncation and actual returned model identity. Secondary findings do not change the label. No further automatic reader recovery follows this protocol.

All previously registered limitations remain: lexical advantage from S copying words; paraphrase penalties for U; quote occurrence is not entailment; mechanical keys can miss the relationship between values/groups, include method/sample counts/age bounds, omit key nativity/disability distinctions or require redundant scope; broad topic phrases; six source clusters; a prose/corpus shift from original PDFs and a changed reader whose identity is not the original extraction model. Thirty new sentences are not 30 independent source draws. This protocol is registered after a known infrastructure failure but before any actual source-reader answer; that chronology must accompany the result. Whatever the outcome, #99 stays open and unchanged, and owner adoption remains open.

Agent: Manus. Committing-agent model unknown; experimental model gpt-6-luna, high. Session: https://manus.im/app/7CHpscabHrc1asY69WMNwg. Based-on main: `b7132c3b0b23f70830f7cf09cf81c08fb6003949`.
