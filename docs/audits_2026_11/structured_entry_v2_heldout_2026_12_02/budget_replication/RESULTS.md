# WO-A3: budget-compatible registered result — comparison inconclusive

**Literal registered label: NOT ADOPTED. Whether the previous RECOMMEND finding holds: NOT ESTABLISHED.** The recorded b = 0, c = 1, p = 1 result is dominated by infrastructure admission errors and empty structured outputs. It is not a clean negative replication and must not be described as evidence that structured entry is worse. No further automatic recovery run is made.

## Registration preceded source-reader calls

The new technical-recovery preregistration was committed at [`ee687700cdf9e05e212e0176fc052503c9c75fcd`](https://github.com/JinnZ2/thermodynamic-accountability-framework/commit/ee687700cdf9e05e212e0176fc052503c9c75fcd), timestamp **2026-12-02T19:57:55Z**. The identical remote branch SHA was verified at 19:57:58Z. A public [pre-run comment](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/102#issuecomment-7357008342) described the separate protocol and preserved first failure. The runner re-verified local/committed material hashes and the remote head before recording its first source-reader start at **19:58:09.683314Z**. It completed at **19:58:49.992385Z**. This result file is a later addition, not a registration edit.

The original registration and first attempt remain unchanged: registration `d87b65749f7771e01b816f5f3bf0592c963f9348`, failed-outcome commit `f605aa0f7d6c9c9f465f53530950965d57c80c3b`. All 180 first-attempt requests were rejected by the per-call budget check before generation. The second protocol was selected because of that admission failure, before any reader answer existed; it was not selected on arm performance. The attempts are not pooled.

## Fixed comparison and literal scores

Thirty entries, five per new BLS source, were frozen before generation. They are absent from #97/#98/#99's saved item/development artifacts and source pool, with no eight-token claim overlap found by the registered builder. The full source texts, neutral measurands, mechanical keys, prompts and corrected scorer stayed unchanged. The reader was `gpt-6-luna`, high effort, 2400 max_completion_tokens, identical for both arms; every admitted response reports that model ID.

The exact original #99 corrected scorer has SHA-256 `486abdd4971efc5d3dcb24af7f0c5bc24f829c690b7249a6c5ac30e616a5ddb1`. Its parser, verifier, other_values exclusion, number/scope matching, majority and decision rules are unchanged. Both the original and second frozen manifests still match every byte.

The registered majority scores are U CORRECT **1/30**, MISSING **29/30**, WRONG **0/30**; S CORRECT **0/30**, MISSING **30/30**, WRONG **0/30**. Therefore b = **0**, c = **1**, exact two-sided sign-test p = **1.0000**, S WRONG = U WRONG = **0**. REQUIRE is false and the weaker RECOMMEND predicate b > c is false. The literal decision is **NOT ADOPTED**.

The only majority U-CORRECT item is `A3-bfef39db`, from family employment. At source level, family employment has U 1/5 and S 0/5; foreign-born, weekly earnings, union membership, work experience and disability each have U 0/5 and S 0/5. All are dominated by missing outputs rather than a balanced answer comparison.

The scorer reports 25/30 U and 30/30 S items with identical run grades, and S quote-verification rate 0.000. Those are not useful reliability/verification estimates: no S field was available to verify. Every item's complete six-answer paired set is missing at least one output; **0/30 items have all six nonempty answers**.

## What actually reached the reader

Of 180 planned calls, **170 were rejected with `llm_concurrency_limit`**, returned as error JSON with no choices. U had 84 such admission errors and S had 86. Six U requests were admitted and completed with nonempty answers and finish_reason `stop`. Four S requests were admitted but returned **empty content with finish_reason `length`** under the fixed cap. No nonempty S answer was produced. Thus there were **174 failed-or-empty slots** and only six usable answers, all U.

The runner made 180 attempts, with no retries. The registered runner treats successful empty responses and no-choice/error responses as terminal. Its explicit transient retry recognized transport/HTTP status failures, but these concurrency errors arrived as no-choice proxy JSON rather than a raised HTTP 429, so that retry path did not run. This is a transport-handling limitation, not evidence about the source or entry format. Six-worker submission compounded the operational failure. No failed slot was regenerated, no cap/model/effort was changed, and the four empty S outputs were not replaced.

This failure is asymmetric between arms: all admitted structured calls were empty at the cap, while all admitted unstructured calls completed. The registered rule appropriately retains that cost for this operational setup, but it cannot separate prompt-form capability from transport/budget constraints. Missing-as-MISSING is necessary to avoid selective replacement; it does not make the substantive comparison identifiable.

`run/outputs.json` retains null/empty values and the six answers as returned. `run/raw/` retains all 180 raw responses; `calls.jsonl` retains request hashes/attempts/times; `call_plan.json` retains submission order; `RUN_STARTED.json` and `RUN_COMPLETED.json` retain chronology; `results.json` and `scorer_summary.txt` are the unmodified corrected scorer's output. `diagnostics.json` derives per-arm/per-source failures, finish reasons and literal scores without regrading.

## Checks and deviations

There was no post-registration change to the corpus, keys, prompts, scorer, parser, verifier, sampling, cap, model or effort. Every planned slot was attempted. There was no outcome-based stopping, extra sample, semantic regrading, pooled analysis or score override. The infrastructure-driven second registration itself is disclosed, not hidden as an original single attempt.

The original corrected scorer selftest passed 17/17 and quote-verifier selftest 18/18 after the first registration. The item/candidate/exclusion files rebuilt byte-for-byte in a disposable copy, without modifying the frozen originals. All 30 permanent A3 IDs are unique and absent from current main. Both frozen manifests still match. The final preflight/CI status is recorded in the submission report and PR body rather than retroactively editing either registration.

## What remains open

The work order's preregister-before-run requirement was met and the recorded runs were scored, but the substantive RECOMMEND replication question remains **inconclusive**. The original #99 result is neither confirmed nor refuted by these failures. The original unknown fetch extraction reader, source layout and corpus also differ from this new reader/BLS study; even a fully completed result would be scoped to those choices.

A future study would need a separately registered, proxy-error-aware and sufficiently paced transport, with an output/effort setting shown feasible on unrelated form-shaped smoke material before registration. It must not selectively regenerate this run's missing cases or overwrite these records. That future experiment is not run here. No repository-wide adoption decision follows. Original #99 stays open and unchanged, and the new work remains draft #102 for owner review.

Agent: Manus; committing-agent model unknown. Experimental reader: gpt-6-luna, high. Session: https://manus.im/app/7CHpscabHrc1asY69WMNwg. No merge, closure, history rewrite or adoption-rule change is made.
