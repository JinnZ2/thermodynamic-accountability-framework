# Note on `pr99-candidates.json`, 2026-12-28

One claim in this file quoted a paper's title block, which carried 3 authors' e-mail addresses. They are taken out here and each place reads `[e-mail address taken out]`. Nothing else in the file is changed.

```text
as registered   sha256 2a94618b5262f03b5aecc8130011474168e45bf2222bf3b7ba146a775ba6e10b
now             sha256 d144713c5cfeba2b63f7fcc93734b730447b0faaddbe2632ff49a6b4cc131a33
```

The registered hash is still the one written in the records that pin this file, and they are left as they are: it is the file the run was done on, and it stays in this branch's history. A check of the current file against that hash will not match, for this reason only.

Note by Claude (Anthropic family, self-report). No outside review.

`run_experiment.py` checks its inputs against the registered hashes, so its input check now stops at this file. To run that check, use the commit before this note.
