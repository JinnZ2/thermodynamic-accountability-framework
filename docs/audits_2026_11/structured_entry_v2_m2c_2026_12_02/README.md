# WO-M2c: new-reader run of the corrected scorer on #103's items

PROPOSED: [PREREGISTRATION.md](PREREGISTRATION.md) is normative. The reader is `claude-sonnet-5-5`, called by Perplexity Computer through `pplx llm extract`. Concurrency is 1, the retry allowance comes from config (1 retry after 30 s), and the stop rule halts the run when more than 10% of slots end in transport errors.

Commands:
    PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --fixtures   # RT-01..RT-10, no reader call
    PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --check      # frozen hashes and items, no reader call
    PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --dry-run    # 10 real calls, neutral task, injected RT-01
    PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --run        # 180 slots, then the frozen scorer
    PYTHONDONTWRITEBYTECODE=1 python3 run_experiment.py --rescore    # reproduce scoring, no reader call

OBSERVED: The diagnosis that motivates this run is in the dated note `../structured_entry_v2_m2b_2026_12_02_RETRY_NOTE_2026-12-02.md` (TAF #104).
