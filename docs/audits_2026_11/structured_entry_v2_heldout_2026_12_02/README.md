# Corrected structured-entry scorer: held-out test (WO-A3)

Status: CLAIMED, 2026-12-02. No experimental reader or scorer run has occurred in this work order. The new preregistration will be committed and pushed before any run; results will be a separate later commit.

This directory is a new test of the corrected scorer pinned by original PR #99 at `49d9cc738892b692a7af14f3b8c88338fc545520`. It does not modify, replace, close or merge #99. Its corrected scorer, parser and verifier will be copied byte-for-byte into a separate frozen dependency layout. The original null/decision thresholds will be declared anew before testing on 30 source-disjoint entries absent from #97/#98/#99, with three independent runs per arm.

The proposed source pool is six official BLS narrative releases: foreign-born workers, union membership, disability, weekly earnings, work experience and family employment. This is a corpus change, not a claim that the original source extracts have been recovered. The original fetch-tool reader's model identity is unknown; the new reader will be explicitly identified and fixed in the preregistration. No held-out pilot will be used for model or prompt selection.

Scope: this new directory only. No adoption policy, shared agent rule or original audit file is changed. Results remain a draft for owner review.

Agent: Manus. Model: unknown for the committing agent; experimental reader to be declared separately. Session: https://manus.im/app/7CHpscabHrc1asY69WMNwg. Based-on: `b7132c3b0b23f70830f7cf09cf81c08fb6003949`.
