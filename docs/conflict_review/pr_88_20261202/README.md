# PR #88 conflict review - 2026-12-02

Status: RESOLUTION_DRAFT; canonical integration preserves both EOF contributions. This is a review of [original PR #88](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/88), not a whole-repository audit. [Draft #101](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/101) was opened immediately after the claim commit, before the canonical append. The original PR and branch remain unchanged. Owner approval is pending; no merge is authorized here.

## Frozen sources

The current default branch is `main` at `b7132c3b0b23f70830f7cf09cf81c08fb6003949`. The original head is `c9dd2329513ac5b36b227a7b328cbf25d9ac6949`; their merge base is `30038f3bbd049558c2e10558776b2f4f7806fb7c`. The source URLs, Git blob IDs and SHA-256 hashes are in `source_manifest.json`.

The GitHub PR metadata reports a different base SHA, `953f1a820c51253bbbb1b30a6215fce26fbc404b`. That is recorded rather than treated as the current branch tip: the GitHub `branches/main` and `git/ref/heads/main` APIs and the fetched `origin/main` all identify `b7132c3b0b23f70830f7cf09cf81c08fb6003949`.

## Actual conflict and both sides

`git merge-tree --write-tree b7132c3b0b23f70830f7cf09cf81c08fb6003949 c9dd2329513ac5b36b227a7b328cbf25d9ac6949` exits 1 and lists only `CLAUDE.md` at stages 1, 2 and 3. It reports a content conflict at the end of the file. The original adds 15 lines: the clone-refspec-note v1.1 block. Main adds the ten-line #82 follow-up there, documenting five schema reader fixes and silent-fill experiments with no choice picked.

Elsewhere in the same file, main adds newer audit notes, run commands, a PR workflow rule and directory entries; it also coarsens personal or location-specific descriptions. These main-side changes are not changes from #88 and must not be reverted. The full main-side diff and original diff are retained in the assigned local evidence directory; only this shared path's semantics are reviewed here.

Main does not contain the note: the exact 460-byte original addition is absent, and searches for `clone-refspec-note`, `Shallow clones are single-branch` and `--no-single-branch` find no matches in the frozen main tree. `git log main -S clone-refspec-note -- CLAUDE.md` finds no carrying commit. The outcome cannot be SUPERSEDED on these sources.

## Preservation plan

Keep the complete main `CLAUDE.md` bytes as an unchanged prefix and append exactly `original_head_CLAUDE - merge_base_CLAUDE`. `clone_refspec_note_original.md` is that exact 15-line, 460-byte suffix, including its initial blank line. Its SHA-256 is `de1326bfa2ceb0f1d3fdb93084b0c63f1953bd35d8bedb7d2a6b5ed2ef2599b3`; do not edit this source copy.

The complete exact merge-base, main and original-head files are preserved outside the clone in the assigned local evidence directory, with the hashes in the manifest. They are also retrievable at the frozen GitHub source URLs. Full old files are not republished in this new PR, because main intentionally coarsened some older personal details. No pinned/verbatim existing record is changed or replaced.

The final byte-preservation check must establish `new_CLAUDE == frozen_main_CLAUDE + exact_original_suffix`, verify every other pre-existing main path is unchanged, and reject conflict markers. This combines the two EOF additions without choosing between them. It does not validate the original note's statement about a first-push tracking-ref failure.

## Review gates

This modifies `CLAUDE.md`, an agent-rules file, so owner approval is required even if preservation and CI checks pass. Overlapping open PRs #83, #87 and original #88 all touch `CLAUDE.md`; this draft must resync if any of them lands, and does not import their unrelated proposed changes. There is no semantic choice proposed between the two EOF contributions: both are retained. CI and preflight are pending at claim time.

## Provenance and reasoning

Agent: Manus
Model: unknown
Session: https://manus.im/app/7CHpscabHrc1asY69WMNwg
Based-on: b7132c3b0b23f70830f7cf09cf81c08fb6003949
Scope: docs/conflict_review/pr_88_20261202/; planned append-only CLAUDE.md; read: root CLAUDE.md, README.md, READING_PROTOCOL.md, AI_ENTRY.md, docs/ai-guidance/for_ai_systems.md, tools/README.md, .github/workflows/chat_paste_check.yml, original PR metadata and both merge-base diffs within CLAUDE.md
Not-checked: whole-repository behavior; unrelated main-side implementations; original first-push tracking-ref claim; owner approval; CI pending at claim time

OBSERVED: The three source contents were read through authenticated gh and matched fetched Git bytes. Merge-tree identifies the single content conflict. Main lacks the exact original addition.

DERIVED: #88 is not superseded. Appending its exact added suffix to the unchanged main file can preserve both contributions without reverting main's later changes.

PROPOSED: Append only the exact original suffix, retain a named source copy and manifest, and leave this PR draft for owner review.

OPEN: Owner approval for the agent-rules addition; final preservation, preflight and CI results pending.

FALSIFIER: A newer main carries the exact note, any original-added byte is missing or altered, any pre-existing main byte changes, or another path is actually conflicted under the frozen merge command.

## Integration update

The proposed append is now present. The targeted local preservation check passes: `CLAUDE.md` equals the complete frozen main bytes plus the exact original 460-byte suffix; all 630 other pre-existing main files are unchanged byte-for-byte. All three full local source archives match their Git blob IDs and manifest SHA-256 hashes. The named suffix is unchanged and no scoped file contains conflict markers. `git diff --cached --check` and the staged chat-paste check passed; the latter has no Python files to check. The fallback preflight on the claim commit passed. Final-head preflight, resync and CI are recorded in the final draft body and assigned report, not inferred from this claim-time record.

Canonical semantic choice between the EOF contributions: VOID. The first-push tracking-ref failure described in the source note is preserved, not independently reproduced. Owner approval remains OPEN because this is an agent-rules-file addition. No existing pinned/verbatim record, license, original PR or original branch was edited.
