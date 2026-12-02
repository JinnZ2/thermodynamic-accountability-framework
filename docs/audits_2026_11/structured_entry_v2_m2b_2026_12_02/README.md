# WO-M2b — fresh corrected-scorer run

OBSERVED: [NULL.md](NULL.md) was committed alone at preregistration SHA `11d1867ce5a911d4e72bcafe673850d98ef25217`, before any experimental reader output. Its null, 30 held-out entries, mechanical keys, source/scorer hashes, exact arm prompts, fixed reader settings, decision and validity rules are immutable. Draft PR: https://github.com/JinnZ2/thermodynamic-accountability-framework/pull/103.

OBSERVED: This folder is distinct from existing draft #102 and original #99. Their contents and PRs are not modified. #97/#98/#99 item/development/candidate records and #102 item/source metadata are excluded. The selection reproduces from three new narrative sources, seed 20261202, and the full pre-run acceptance/rejection ledger in NULL.md and `provenance/chosen.json`.

PROPOSED: The second commit adds `run_experiment.py`, exact hash-pinned copies of the corrected #99 scorer and dependencies under `frozen/`, frozen sources under `sources/`, immutable prior exclusion/probe/catalog evidence under `provenance/`, and materialized `items.json`. The third commit adds all reader attempts, outputs, scores, validity checks, and the result report. No scorer changes or result-dependent reruns are permitted.

PROPOSED: Run the input/selection and implementation-selftest check without any API calls:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --check
```

PROPOSED: Generate the preregistered 180 call slots exactly once, from a clean committed branch, then score with the unchanged scorer:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --run
```

PROPOSED: Reproduce the existing result JSON without new model calls, writing a distinct `verification/` directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --rescore
```

OBSERVED: The API reader is requested as `gpt-6-luna`, low reasoning effort, 1600 maximum completion tokens, through the sandbox OpenAI-compatible API. The original Perplexity fetch extractor is unavailable here. This is a disclosed new-reader test of the corrected scorer, not an exact-reader replication. The committing agent's model is unknown; it is not inferred from the API reader. No credentials are included in artifacts.

OBSERVED: Verbatim source data, imported historical records, and raw model responses are preserved as data; newly authored assertions and interpretation are tagged. Hidden model build, internal caching, population-estimate validation, and GPT's later blind review remain VOID. The lexical scoring and three-source clustering limitations are fixed before the run in NULL.md. No adoption policy, DRT/PRT/PGL entry, or original result is changed, and no merge is attempted.

## Recorded outcome

OBSERVED: The registered run preserved all 180 attempted slots, but only U 6/90 and S 8/90 returned nonempty text; 166 requests were rejected with `llm_concurrency_limit`. The runner did not recognize that code as transient and made no second attempt for those slots. This retry-classification deviation is recorded in [RESULTS.md](RESULTS.md), not repaired after seeing outputs.

DERIVED: The literal corrected-scorer verdict is NOT ADOPTED (b=0, c=1, p=1.0, zero WRONG majorities), but the preregistered validity gate fails. Whether RECOMMEND holds is therefore inconclusive / VOID, not a substantive negative finding. All raw responses/errors remain available for the later blind review. Deterministic rescoring reproduced the full result JSON without any new reader calls.
