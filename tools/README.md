# tools/

Repo-hygiene scripts. stdlib only.

- `chat_paste_check.py`   detect chat-paste contamination
- `chat_paste_fix.py`     auto-fix the mechanical subset
- `reasoning_trace_check.py` PRT check 6: flag money->energy, cross-position, average and generalizing sentences missing position/scope/hops/coverage/spread (lexical; flags are prompts, not verdicts)
- `scope_carry_check.py`  scope-carry check (lexical). Tested 2026-11-29 and NOT ADOPTED: caught 4/6 known scope errors (1 for the intended reason) but fired on 78% of correct claims; see `docs/audits_2026_11/scope_carry/RESULTS.md`. Kept so the result can be rerun.
- `expiry_check.py`       check `docs/expiry_register.json` against the tree; `--write` renders the `.md`

Run on staged files before commit:

    python tools/chat_paste_check.py --staged

Run on the whole tree:

    find . -name "*.py" -not -path "./.git/*" -print0 \
      | xargs -0 python tools/chat_paste_check.py

Auto-fix the mechanical subset (smart quotes, ellipsis,
bold-dunders, lone ``` fences):

    python tools/chat_paste_fix.py path/to/file.py
