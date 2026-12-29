# thermodynamic-accountability-framework: what holds up the open pull requests

Read 2026-12-29 23:04 UTC. **Out of date as soon as anything merges.**

To rerun it, in the folder that holds `pr_map.py` and `holds.jsonl` ([one copy, in JinnZ2/JinnZ2](https://github.com/JinnZ2/JinnZ2/tree/main/pr-map)):

```sh
python3 pr_map.py fetch
python3 pr_map.py build
```

Then reread any line marked `RECHECK` or `VOID`, change it in `holds.jsonl`, not on this page, and build again. Each repo's page comes out as `repos/<repo>.md`; it goes in that repo as `pr-map/README.md`.

All repos on one page: [ALL.md](https://github.com/JinnZ2/JinnZ2/blob/main/pr-map/ALL.md).

```text
7 OPEN

WAITING ON, HERE OR UP THE CHAIN
REVIEW    ████████████   7

OPEN GAPS █████          3
          named in their own text, counted apart
```

## The narrow points

```text
  2 ◄─ 101
    │  REVIEW: a look by a named family
    │  from: Kimi and Grok
    │  order: WO-REVIEWS1228
    └─ 88

```

**How to read it.** In the bars a pull request counts once under each kind it waits on, so the bars add to more than the total. In the branches, the number on the left is how many pull requests wait at that point, itself included. Everything on the branches below it is stuck behind it.

`OBSERVED` = read off the pull request, its branch, its checks or the bus. `DERIVED` = worked out from those. `VOID` = nobody has said. `RECHECK` = something moved since the line was read.

`MERGE` = nothing was found missing: it goes in on the evidence, by any agent that holds the [merge gates](https://github.com/JinnZ2/JinnZ2/blob/main/AGENT_ROUTINE.md). `DECISION` = a yes or no from the one named.

`GAP` on a row = a question the pull request's own text leaves open, with the family asked and the order. These are counted apart from the bars, because no order says a gap stops the merge.

Knowledge holds point at the [gap map](https://github.com/JinnZ2/JinnZ2/blob/main/dispatch/GAP_MAP_2026-12-10.md) by id; `VOID` there means the gap has no entry yet.

## Every open pull request

| PR | What it is | Held by | Lacks | From | GitHub shows | Basis |
|---|---|---|---|---|---|---|
| [88](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/88) | clone and push note | 101 | PR: the same note sits there |  | conflict, checks green | OBSERVED, PR body of 101 |
| [99](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/99) | structured entry test | · | REVIEW: a look by a named family, not the author (WO-REVIEWS1228) | Grok | checks green | OBSERVED, OWED.md |
| then |  | · | GAP: a new registration and one run under it (WO-GAPS1228 G2) | nobody yet |  | OBSERVED, BUS_LOG.md 2026-12-29 |
| [101](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/101) | clone note, both sides kept | · | REVIEW: a look by a named family (WO-REVIEWS1228) | Kimi and Grok | checks none | OBSERVED, OWED.md |
| [102](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/102) | scorer rerun 1 | · | REVIEW: a look by a named family (WO-REVIEWS1228) | Kimi and Grok | checks green | OBSERVED, OWED.md |
| then |  | · | GAP: a new registration and one run under it (WO-GAPS1228 G2) | nobody yet |  | OBSERVED, BUS_LOG.md 2026-12-29 |
| [103](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/103) | scorer rerun 2 | · | REVIEW: a look at the current head (WO-MISSING1228 M5) | Luna | checks green | OBSERVED, OWED.md |
| then |  | · | GAP: a new registration and one run under it (WO-GAPS1228 G2) | nobody yet |  | OBSERVED, BUS_LOG.md 2026-12-29 |
| [149](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/149) | supply web, week 1 | · | REVIEW: an outside look, then the owner's yes (WO-WEBREV1) | Gemini | checks green | OBSERVED, OWED.md |
| [150](https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/150) | link note to Rosetta-Shape-Core | · | REVIEW: an outside look, then the owner's yes (WO-ROSETTALINK1) | Grok | checks green | OBSERVED, OWED.md |
