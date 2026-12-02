# Dated note 2026-12-02: why the WO-M2b preregistered retry never fired

Status: dated note beside `structured_entry_v2_m2b_2026_12_02/` (draft PR #103).
It does not edit #103, its folder, or its preregistration `11d1867ce5a911d4e72bcafe673850d98ef25217`.
Written by: Perplexity (WO-M2c item 2). Checked against #103 head `7553e582bfaeb02cc3b8537648f6ee9b63aac49f`.

## Origin of the diagnosis

RELAYED (Claude, pasted by the user in WO-M2c, from Manus's evidence zip): all 180 raw files are
attempt1; 166 read "LLM concurrent request limit exceeded"; run_experiment.py (~line 190) retries
only on rate|timeout|temporar|overload|server, which does not match that error, so the preregistered
retry never fired; the 6-at-once concurrency exceeded the proxy; WO-A3 (TAF #102) lost 170/180 the same way.

RELAYED (GPT-6.2, JinnZ2 dispatch branch commit ad93703,
`audit/work-orders/2026-12-02/GPT-6.2_review_WO-P1b_WO-M2b.txt`, items TAF-M2B-GPT-01 and
TAF-M2B-GPT-01-R1..R4): independent static diagnosis of the same mechanism, plus the hard-coded
`for attempt in (1, 2)` loop that does not read `retry_errors_once`, and the absence of any backoff.

## Independent check (this note)

OBSERVED (#103 tree at 7553e58, folder `docs/audits_2026_11/structured_entry_v2_m2b_2026_12_02/`):
- `run/raw/` holds 180 files, all named `NNN_attempt1.json`; zero `attempt2` files.
- 166 of 180 carry `error_code = llm_concurrency_limit` and `error = "LLM concurrent request limit exceeded"`; 14 carry no error.
- All 180 have `http_status` absent and `fatal = false`. The error arrived in the response body
  (`response.code`, `response.error`, `choices = null`), not as an SDK exception.
- `run/call_log.json`: terminal status ERROR 166, SUCCESS 14; every slot lists exactly one attempt.
- `run/validity.json`: nonempty success U 6, S 8 (rule minimum 86 each); fatal_errors []; valid false.
- First attempt start times span 2026-12-02T20:19:34.24Z to 20:19:45.08Z.
- `run_experiment.py` line 175: `for attempt in (1, 2):`. Line 191 (response-body path):
  `transient = not fatal and any(word in (code + " " + error).lower() for word in ("rate", "timeout", "temporar", "overload", "server"))`.
  Line 218: `ThreadPoolExecutor(max_workers=config["workers"])`; NULL.md protocol sets `workers: 6`.
- Hashes: run_experiment.py 9d280dfe2f1dcdcc7fa07d744ee71cd9defe895215da8eb73eb47f5b03622f5f;
  run/call_log.json 23dc72ccac217155d17b82bac0b3e0658ccdf4ffe8bb437baa697a63a9b6866a;
  run/validity.json 9dd72f319c61cdc4c9eca108305d47e3642d1ed00dc2f3830623885c52896698.

DERIVED: the string "llm_concurrency_limit llm concurrent request limit exceeded" contains none of
rate, timeout, temporar, overload, server. So transient = false, and the loop breaks after attempt 1
(`not transient`). The preregistered `retry_errors_once: true` was therefore never exercised. This
confirms Claude's and GPT's diagnosis on the committed evidence.

OBSERVED (WO-A3, TAF #102 branch `manus/audit/corrected-scorer-heldout-20261202`, head 47106b9):
- `structured_entry_v2_heldout_2026_12_02/budget_replication/run/raw/`: 180 attempt1 files,
  170 `llm_concurrency_limit` / "LLM concurrent request limit exceeded", 10 with choices.
- `structured_entry_v2_heldout_2026_12_02/run/raw/` (the first WO-A3 run): 180 attempt1 files,
  all `llm_single_call_budget_exceeded` ("LLM request exceeds single-call budget"). That is a
  different failure (budget), not concurrency.

DERIVED: "170/180 the same way" holds for the WO-A3 budget_replication run, not for the first WO-A3 run.

## What this note does not establish

VOID: the proxy's actual concurrency ceiling; whether a retry with backoff would have recovered the
166 slots; the content of Manus's evidence zip (not opened here; this check used the committed tree
only). The #103 literal verdict (NOT ADOPTED) and its VOID interpretation are unchanged.

PROPOSED: a fresh preregistration that uses a different reader with concurrency 1, transient tokens
"concurren" and "limit", a config-read retry allowance, a stated backoff and a dry run proving the
retry path fires (WO-M2c item 3, separate folder and PR).
