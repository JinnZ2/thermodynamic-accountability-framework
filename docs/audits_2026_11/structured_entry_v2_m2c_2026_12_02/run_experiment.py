#!/usr/bin/env python3
"""PROPOSED: WO-M2c runner. PREREGISTRATION.md and config.json are normative.

--fixtures  run RT-01..RT-10 (no reader call)
--check     verify frozen inputs, hashes and the inherited #103 protocol (no reader call)
--dry-run   10 real reader calls on a neutral task, with one injected RT-01 error (dry_run/)
--run       180 registered slots, concurrency 1, stop rule, then frozen scorer (run/)
--rescore   rescore run/outputs.json into verification/ (no reader call)
"""
import argparse
import collections
import hashlib
import json
import pathlib
import platform
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import retry_policy as RP

PREREG_FILES = ["PREREGISTRATION.md", "config.json", "retry_policy.py", "run_experiment.py", "tests/test_retry_fixtures.py"]


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def load():
    config = json.loads((ROOT / "config.json").read_text())
    null_path = ROOT / config["base_protocol"]["null_copy"]
    assert digest(null_path) == config["base_protocol"]["null_sha256"], "copied #103 NULL.md changed"
    base = json.loads(re.search(r"```json\n(.*?)\n```", null_path.read_text(), re.S).group(1))
    return config, base


def check(config, base):
    hashes = {}
    for name, expected in base["frozen_sha256"].items():
        if not name.startswith("frozen/"):
            continue  # #103 provenance/exclusion records are not copied; only scorer code is
        hashes[name] = digest(ROOT / name)
        assert hashes[name] == expected, "changed frozen file: " + name
    assert len(hashes) == 5 and "frozen/v2/score.py" in hashes, "frozen scorer files missing"
    for source in base["sources"].values():
        hashes[source["path"]] = digest(ROOT / source["path"])
        assert hashes[source["path"]] == source["sha256"], "changed source " + source["path"]
    items = json.loads((ROOT / "items.json").read_text())["items"]
    assert items == base["items"] and len(items) == 30
    assert config["concurrency"] == 1
    return {"status": "OBSERVED", "hashes_match": True, "entries": 30, "planned_slots": 180, "input_sha256": hashes}


def make_request(config, base, source_text, task):
    reader = config["reader"]
    return {
        "model": reader["model"],
        "instruction": base["system_prompt"] + reader["instruction_suffix"],
        "input": {reader["input_field"]: base["source_prefix"] + source_text + base["source_suffix"] + task},
        "output_schema": reader["output_schema"],
        "max_tokens": reader["max_tokens"],
        "timeout_seconds": reader["timeout_seconds"],
    }


def pplx_transport(request, attempt):
    """Real transport: one `pplx llm extract` invocation, one JSONL line."""
    cmd = ["pplx", "llm", "extract", "--instruction", request["instruction"], "--output-schema", json.dumps(request["output_schema"]),
           "--model", request["model"], "--max-tokens", str(request["max_tokens"])]
    base = dict(http_status=None, provider_retryable=None, exception_type=None, output=None, finish_reason=None, code=None, message=None)
    try:
        proc = subprocess.run(cmd, input=json.dumps(request["input"], ensure_ascii=False) + "\n", capture_output=True, text=True, timeout=request["timeout_seconds"])
    except subprocess.TimeoutExpired as error:
        return dict(base, representation="exception", exception_type="TimeoutExpired", message=str(error), raw={"timeout": True})
    raw = {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
    lines = [json.loads(line) for line in proc.stdout.splitlines() if line.strip().startswith("{")] if proc.stdout else []
    results = [line for line in lines if "results" in line]
    if proc.returncode != 0 or not results:
        top = next((line["error"] for line in lines if isinstance(line.get("error"), dict)), {})
        return dict(base, representation="exception", exception_type="ProcessError", code=top.get("code") or "process_error",
                    message=top.get("message") or (proc.stderr.strip() or "no result line")[:2000], raw=raw)
    entry = results[0]["results"][0] if results[0]["results"] else {}
    raw["cost_usd"] = results[0].get("cost_usd")
    if entry.get("error"):
        err = entry["error"]
        return dict(base, representation="body", code=err.get("code"), message=err.get("message"), provider_retryable=err.get("retryable"), raw=raw)
    result = entry.get("result")
    if not isinstance(result, dict) or not isinstance(result.get("answer"), str):
        return dict(base, representation="body", code="missing_answer", message="result lacks string field 'answer'", raw=raw)
    return dict(base, representation="success", output=result["answer"], raw=raw)


def write_attempts(raw_dir, prefix, record, request):
    names = []
    for ev in record["attempts"]:
        name = f"{prefix}_attempt{ev['attempt']}.json"
        save(raw_dir / name, dict(status="OBSERVED", request=request, **ev))
        names.append("raw/" + name)
    if not record["attempts"]:
        name = f"{prefix}_skipped.json"
        save(raw_dir / name, dict(status="OBSERVED", slot=record["slot"], terminal_status=record["terminal_status"], skip=record.get("skip_reason"), output=None))
        names.append("raw/" + name)
    return names


def manifest_base(config, mode):
    return dict(status="OBSERVED", mode=mode, runner_commit_sha=git("rev-parse", "HEAD"), prereg_file_sha256={f: digest(ROOT / f) for f in PREREG_FILES},
                started_utc=RP.utc(), python=platform.python_version(), reader=config["reader"], concurrency=config["concurrency"], retry_policy=config["retry_policy"])


def dry_run(config, base):
    out = ROOT / "dry_run"
    out.mkdir(exist_ok=False)
    dr = config["dry_run"]
    manifest = manifest_base(config, "dry_run")
    save(out / "manifest.json", manifest)
    stop = RP.GlobalStop()
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        time.sleep(seconds)

    records, real_calls = [], [0]
    for i in range(dr["real_calls"]):
        key = dr["source_rotation"][i % len(dr["source_rotation"])]
        request = make_request(config, base, (ROOT / base["sources"][key]["path"]).read_text(), dr["task"])
        inj = dr["inject"]

        def transport(req, attempt, i=i):
            if i == inj["dry_slot"] and attempt == inj["attempt"]:
                return dict(representation="body", code=inj["code"], message=inj["message"], http_status=None, provider_retryable=None,
                            exception_type=None, output=None, finish_reason=None, injected=True, raw={"injected_fixture": inj["fixture"]})
            real_calls[0] += 1
            return pplx_transport(req, attempt)

        record = RP.run_slot(i, request, transport, config["retry_policy"], stop, sleep, config["concurrency"])
        record.update(source_key=key, attempt_files=write_attempts(out / "raw", f"dry{i:02d}", record, request))
        records.append(record)
        print(f"OBSERVED dry{i:02d} {key} {record['terminal_status']} attempts={len(record['attempts'])}", flush=True)
    first = records[0]["attempts"]
    errors = sum(r["terminal_status"] in RP.TRANSPORT_ERROR_TERMINALS for r in records)
    checks = {
        "injected_attempt1_retryable_by_T3_concurren": first[0]["injected"] and first[0]["classification"] == RP.RETRYABLE and first[0]["classification_rule_id"] == "T3_TOKEN" and first[0]["matched_token_or_code"] == "concurren",
        "retry_decision_RETRY": first[0]["retry_decision"] == "RETRY",
        "observed_backoff_ge_30s": len(sleeps) >= 1 and sleeps[0] >= 30 and len(first) == 2 and first[1]["backoff_before_this_attempt"]["seconds"] >= 30,
        "attempt2_real_call_recorded": len(first) == 2 and not first[1]["injected"],
        "no_fatal": not any(r["terminal_status"] == "ERROR_FATAL" for r in records),
        "transport_error_slots_le_1": errors <= 1,
        "all_10_accounted": len(records) == dr["real_calls"],
        "real_reader_calls": real_calls[0],
    }
    passed = all(v for k, v in checks.items() if k != "real_reader_calls") and real_calls[0] >= dr["real_calls"]
    result = dict(status="OBSERVED", checks=checks, passed=passed, sleeps=sleeps, terminal_status_counts=dict(collections.Counter(r["terminal_status"] for r in records)),
                  outputs={f"dry{r['slot']:02d}": r["output"] for r in records})
    save(out / "call_log.json", records)
    save(out / "dry_run_result.json", result)
    manifest.update(finished_utc=RP.utc(), passed=passed)
    save(out / "manifest.json", manifest)
    print("OBSERVED dry run: " + json.dumps(dict(checks=checks, passed=passed)), flush=True)
    return passed


def score(destination):
    destination.mkdir(parents=True, exist_ok=False)
    proc = subprocess.run([sys.executable, str(ROOT / "frozen/v2/score.py"), str(ROOT / "items.json"), str(ROOT / "run/outputs.json"), str(ROOT / "sources"), str(destination / "results.json")],
                          check=True, capture_output=True, text=True, cwd=str(ROOT / "frozen/v2"))
    (destination / "scorer_stdout.txt").write_text(proc.stdout)
    data = json.loads((destination / "results.json").read_text())
    sys.path.insert(0, str(ROOT / "frozen/v2"))
    import score as S
    inputs = data["summary"]["MAIN"]["decision_inputs"]
    save(destination / "exact_sign_test.json", {"status": "DERIVED", "b": inputs["b"], "c": inputs["c"], "exact_two_sided_p": S.sign_p(inputs["b"], inputs["c"]), "calculation": "unchanged frozen score.sign_p"})
    return data


def run(config, base, checks):
    dry = json.loads((ROOT / "dry_run/dry_run_result.json").read_text())
    assert dry["passed"], "dry run did not pass; main run forbidden"
    out = ROOT / "run"
    out.mkdir(exist_ok=False)
    manifest = manifest_base(config, "run")
    manifest["input_checks"] = {k: v for k, v in checks.items()}
    save(out / "manifest.json", manifest)
    stop = RP.GlobalStop()
    rule = config["stop_rule"]
    sources = {key: (ROOT / meta["path"]).read_text() for key, meta in base["sources"].items()}
    slots = [(r, item, arm) for r in range(base["runs_per_arm"]) for item in base["items"] for arm in ("U", "S")]
    records, transport_errors = [], 0
    for index, (run_index, item, arm) in enumerate(slots):
        task = base["prompt_u" if arm == "U" else "prompt_s"].format(m=item["measurand"])
        request = make_request(config, base, sources[item["source_key"]], task)
        record = RP.run_slot(index, request, pplx_transport, config["retry_policy"], stop, time.sleep, config["concurrency"])
        record.update(id=item["id"], arm=arm, run_index=run_index + 1, request_sha256=hashlib.sha256(json.dumps(request, sort_keys=True, ensure_ascii=False).encode()).hexdigest())
        if record["terminal_status"] in RP.TRANSPORT_ERROR_TERMINALS:
            transport_errors += 1
            if transport_errors > rule["halt_when_transport_error_slots_exceed"]:
                stop.set("STOP_RULE: transport-error slots %d > %d" % (transport_errors, rule["halt_when_transport_error_slots_exceed"]), index)
        record["attempt_files"] = write_attempts(out / "raw", f"{index:03d}", record, request)
        records.append(record)
        print(f"OBSERVED slot={index:03d} {item['id']} {arm}{run_index + 1} {record['terminal_status']} attempts={len(record['attempts'])}", flush=True)
    outputs = {item["id"]: {arm: [None] * base["runs_per_arm"] for arm in ("U", "S")} for item in base["items"]}
    for record in records:
        outputs[record["id"]][record["arm"]][record["run_index"] - 1] = record["output"]
    save(out / "call_log.json", records)
    save(out / "outputs.json", outputs)
    vr = base["validity_rule"]
    validity = dict(status="OBSERVED", planned_slots=180, accounted_slots=len(records),
                    terminal_status_counts=dict(collections.Counter(r["terminal_status"] for r in records)),
                    attempts_total=sum(len(r["attempts"]) for r in records), retries_fired=sum(len(r["attempts"]) > 1 for r in records),
                    transport_error_slots=transport_errors, stop_state=stop.state(),
                    nonempty_success_each_arm={arm: sum(r["arm"] == arm and r["terminal_status"] == "SUCCESS" for r in records) for arm in ("U", "S")},
                    length_finishes_observed=sum(r["terminal_status"] == "TRUNCATED" for r in records),
                    length_finish_observability="VOID: transport exposes no finish_reason; only explicit length signals are counted",
                    hashes_match=checks["hashes_match"])
    halted = stop.is_set()
    validity["halted"] = halted
    validity["valid"] = (not halted and validity["accounted_slots"] == 180 and validity["hashes_match"] and validity["length_finishes_observed"] <= vr["maximum_length_finishes"]
                         and all(n >= vr["minimum_nonempty_success_each_arm"] for n in validity["nonempty_success_each_arm"].values()))
    if halted:
        validity["interpretation"] = "VOID: run halted (" + str(stop.reason) + "); nothing scored"
        save(out / "validity.json", validity)
        manifest.update(finished_utc=RP.utc(), valid=False, halted=True, scored=False)
        save(out / "manifest.json", manifest)
        print("OBSERVED validity: " + json.dumps(validity), flush=True)
        return
    validity["interpretation"] = "eligible for frozen-rule interpretation" if validity["valid"] else "VOID: validity gate failed; literal scorer verdict retained"
    save(out / "validity.json", validity)
    data = score(out / "scoring")
    manifest.update(finished_utc=RP.utc(), valid=validity["valid"], halted=False, scored=True, outputs_sha256=digest(out / "outputs.json"),
                    call_log_sha256=digest(out / "call_log.json"), literal_decision=data["summary"]["DECISION"])
    save(out / "manifest.json", manifest)
    print("OBSERVED validity: " + json.dumps(validity), flush=True)
    print("DERIVED frozen scorer summary: " + json.dumps(data["summary"]), flush=True)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for flag in ("--fixtures", "--check", "--dry-run", "--run", "--rescore"):
        group.add_argument(flag, action="store_true")
    args = parser.parse_args()
    if args.fixtures:
        proc = subprocess.run([sys.executable, "-m", "unittest", "-v", "tests.test_retry_fixtures"], cwd=str(ROOT))
        sys.exit(proc.returncode)
    config, base = load()
    checks = check(config, base)
    print("OBSERVED input checks: " + json.dumps({k: v for k, v in checks.items() if k != "input_sha256"}), flush=True)
    if args.dry_run or args.run:
        assert not git("status", "--porcelain", "--", "."), "commit the preregistration and inputs before any reader call"
        assert (ROOT / "fixtures_result.txt").exists() and "OK" in (ROOT / "fixtures_result.txt").read_text().splitlines()[-1], "fixtures must pass first"
    if args.dry_run:
        sys.exit(0 if dry_run(config, base) else 1)
    if args.run:
        run(config, base, checks)
    if args.rescore:
        data = score(ROOT / "verification")
        assert data == json.loads((ROOT / "run/scoring/results.json").read_text()), "rescoring differs"
        print("OBSERVED: frozen scorer reproduces complete result JSON without any reader call")


if __name__ == "__main__":
    main()
