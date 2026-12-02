#!/usr/bin/env python3
"""PROPOSED: WO-M2b runner; NULL.md is normative. No repair/resampling after generation.

--check validates frozen inputs/selection and runs only implementation selftests.
--run generates the registered calls exactly once, then invokes the frozen scorer.
--rescore recomputes existing outputs in a separate verification directory; no API calls.
"""
import argparse
import collections
import concurrent.futures
import datetime
import hashlib
import importlib.metadata
import json
import pathlib
import platform
import random
import re
import subprocess
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parent
PREREG = "11d1867ce5a911d4e72bcafe673850d98ef25217"
NULL_SHA256 = "2bbe5584f54079ac4f9346e4c5119dd9a34aa639c54522bec0e3b0f557ab6566"
sys.path.insert(0, str(ROOT / "frozen/v2"))
import score as S
import sample_items as SAMPLER
import verifier as V


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def protocol():
    text = (ROOT / "NULL.md").read_text()
    return json.loads(re.search(r"```json\n(.*?)\n```", text, re.S).group(1))


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def shingles(text):
    tokens = V.tokens(text)
    return {" ".join(tokens[i:i + 8]) for i in range(max(0, len(tokens) - 7))}


def check_inputs(config, selftests=False):
    assert digest(ROOT / "NULL.md") == NULL_SHA256, "NULL.md changed"
    relative = str(ROOT.relative_to(pathlib.Path(git("rev-parse", "--show-toplevel"))))
    registered = subprocess.check_output(["git", "-C", str(ROOT), "show", PREREG + ":" + relative + "/NULL.md"])
    assert hashlib.sha256(registered).hexdigest() == NULL_SHA256
    assert subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", PREREG, "HEAD"]).returncode == 0
    hashes = {}
    for name, expected in config["frozen_sha256"].items():
        hashes[name] = digest(ROOT / name)
        assert hashes[name] == expected, "changed frozen file: " + name
    for source in config["sources"].values():
        hashes[source["path"]] = digest(ROOT / source["path"])
        assert hashes[source["path"]] == source["sha256"]
    items = json.loads((ROOT / "items.json").read_text())["items"]
    assert items == config["items"], "materialized items differ from NULL"
    assert len(items) == 30 and len({x["id"] for x in items}) == 30
    assert all(x["stratum"] == "MAIN" for x in items)
    assert collections.Counter(x["source_key"] for x in items) == {"tenure": 10, "youth": 10, "hsgec": 10}
    assert not set(x["url"] for x in items) & set(config["excluded_source_urls"])
    old_shingles = set()
    for name in config["selection"]["excluded_prior_files"]:
        for text in strings(json.loads((ROOT / "provenance" / name).read_text())):
            old_shingles.update(shingles(text))
    generated = []
    for key in ["tenure", "youth", "hsgec"]:
        for text in SAMPLER.sentences((ROOT / config["sources"][key]["path"]).read_text()):
            nums, vals = SAMPLER.values(text)
            if vals and len(nums) <= 8 and any(c != "time" for c in SAMPLER.matched(text)) and not any(marker in text for marker in SAMPLER.REF_MARKS):
                generated.append(dict(source_key=key, sentence=text, **SAMPLER.make_keys(text)))
    pool = json.loads((ROOT / "provenance/candidate_pool.json").read_text())
    assert generated == pool, "candidate pool did not reproduce"
    order = sorted(range(len(pool)), key=lambda i: (pool[i]["source_key"], pool[i]["sentence"]))
    random.Random(config["selection"]["seed"]).shuffle(order)
    selected, seen, per, decisions = [], set(), collections.Counter(), []
    exclusions = config["selection"]["predefined_exclusions"]
    for index in order:
        item = pool[index]
        key = item["source_key"]
        signature = json.dumps([key, item["key_value"], item["key_scope"]], sort_keys=True)
        reason = exclusions.get(str(index), "")
        if not reason and shingles(item["sentence"]) & old_shingles:
            reason = "8-word overlap with prior entry/development/candidate record"
        if not reason and signature in seen:
            reason = "duplicate source/value/scope signature"
        if not reason and per[key] >= 10:
            reason = "source quota already 10"
        if reason:
            decisions.append(dict(pool_index=index, status="OBSERVED", decision="REJECT", reason=reason))
            continue
        selected.append(index)
        seen.add(signature)
        per[key] += 1
        decisions.append(dict(pool_index=index, status="OBSERVED", decision="ACCEPT", reason="eligible; no old 8-word overlap; distinct signature; source quota not full"))
        if len(selected) == 30:
            break
    assert selected == [item["pool_index"] for item in items]
    assert decisions == config["selection"]["decisions"]
    for item in items:
        assert not shingles(item["sentence"]) & old_shingles
        assert all(not S.has_num(item["measurand"], value) for value in item["key_value"])
        assert all(not S.has_tok(item["measurand"], alt) for group in item["key_scope"] for alt in group)
        for key, value in SAMPLER.make_keys(item["sentence"]).items():
            assert item[key] == value
    if selftests:
        assert S.selftest(), "frozen scorer selftest failed"
        result = subprocess.run([sys.executable, str(ROOT / "frozen/v2/verifier.py"), "--selftest"], check=True, capture_output=True, text=True)
        print(result.stdout, end="")
    return {"status": "OBSERVED", "hashes_match": True, "selection_reproduced": True, "prior_8word_overlaps": 0, "entries": 30, "planned_calls": 180, "preregistration_sha": PREREG, "null_sha256": NULL_SHA256, "input_sha256": hashes}


def score_existing(config, destination):
    destination.mkdir(parents=True, exist_ok=False)
    result = subprocess.run([sys.executable, str(ROOT / "frozen/v2/score.py"), str(ROOT / "items.json"), str(ROOT / "run/outputs.json"), str(ROOT / "sources"), str(destination / "results.json")], check=True, capture_output=True, text=True)
    (destination / "scorer_stdout.txt").write_text(result.stdout)
    data = json.loads((destination / "results.json").read_text())
    b = data["summary"]["MAIN"]["decision_inputs"]["b"]
    c = data["summary"]["MAIN"]["decision_inputs"]["c"]
    save(destination / "exact_sign_test.json", {"status": "DERIVED", "b": b, "c": c, "exact_two_sided_p": S.sign_p(b, c), "calculation": "unchanged frozen score.sign_p"})
    return data


def run(config, check):
    from openai import OpenAI
    run_dir = ROOT / "run"
    run_dir.mkdir(exist_ok=False)
    raw_dir = run_dir / "raw"
    raw_dir.mkdir()
    manifest = dict(status="OBSERVED", preregistration_sha=PREREG, runner_commit_sha=git("rev-parse", "HEAD"), runner_sha256=digest(pathlib.Path(__file__)), started_utc=utc(), python=platform.python_version(), openai_sdk=importlib.metadata.version("openai"), requested_model=config["model"], reasoning_effort=config["reasoning_effort"], max_completion_tokens=config["max_completion_tokens"], input_checks=check)
    save(run_dir / "manifest.json", manifest)
    stop = threading.Event()
    stop_reasons = []
    lock = threading.Lock()
    sources = {key: (ROOT / meta["path"]).read_text() for key, meta in config["sources"].items()}
    slots = [(i, item, arm, run_index) for i, (run_index, item, arm) in enumerate((r, item, arm) for r in range(3) for item in config["items"] for arm in ("U", "S"))]

    def generate(slot):
        index, item, arm, run_index = slot
        record = dict(status="OBSERVED", slot=index, id=item["id"], arm=arm, run_index=run_index + 1, attempts=[])
        if stop.is_set():
            record.update(terminal_status="SKIPPED_FATAL", output=None, error="VOID: generation not attempted after fatal proxy error")
            save(raw_dir / f"{index:03d}_skipped.json", record)
            return record
        task = config["prompt_u" if arm == "U" else "prompt_s"].format(m=item["measurand"])
        request = dict(model=config["model"], messages=[dict(role="system", content=config["system_prompt"]), dict(role="user", content=config["source_prefix"] + sources[item["source_key"]] + config["source_suffix"] + task)], max_completion_tokens=config["max_completion_tokens"], reasoning={"effort": config["reasoning_effort"]})
        record.update(request_sha256=hashlib.sha256(json.dumps(request, sort_keys=True, ensure_ascii=False).encode()).hexdigest())
        for attempt in (1, 2):
            if attempt == 2 and stop.is_set():
                break
            evidence = dict(status="OBSERVED", slot=index, id=item["id"], arm=arm, run_index=run_index + 1, attempt=attempt, started_utc=utc(), request=request)
            transient = False
            fatal = False
            try:
                client = OpenAI(max_retries=0, timeout=config["timeout_seconds"])
                response = client.chat.completions.create(model=request["model"], messages=request["messages"], max_completion_tokens=request["max_completion_tokens"], extra_body={"reasoning": request["reasoning"]})
                raw = response.model_dump(mode="json")
                evidence["response"] = raw
                if raw.get("error") or not raw.get("choices"):
                    code = str(raw.get("code", "proxy_error"))
                    error = str(raw.get("error", "missing choices"))
                    evidence.update(error_code=code, error=error)
                    fatal = any(word in (code + " " + error).lower() for word in ("budget", "insufficient", "unsupported", "unauthorized", "invalid session", "blocked", "not ready"))
                    transient = not fatal and any(word in (code + " " + error).lower() for word in ("rate", "timeout", "temporar", "overload", "server"))
                    record.update(terminal_status="ERROR", output=None)
                else:
                    choice = raw["choices"][0]
                    output = choice["message"].get("content")
                    reason = choice.get("finish_reason")
                    record.update(output=output, finish_reason=reason, returned_model=raw.get("model"), usage=raw.get("usage"), terminal_status="TRUNCATED" if reason == "length" else "SUCCESS" if output and output.strip() else "EMPTY")
            except Exception as error:
                status_code = getattr(error, "status_code", None)
                evidence.update(error_type=type(error).__name__, error=str(error), http_status=status_code)
                fatal = status_code in (400, 401, 403, 404) or any(word in str(error).lower() for word in ("budget", "insufficient credits", "unsupported model", "invalid session"))
                transient = not fatal and (status_code in (408, 409, 429) or (status_code is not None and status_code >= 500) or type(error).__name__ in ("APITimeoutError", "APIConnectionError"))
                record.update(terminal_status="ERROR", output=None)
            evidence["finished_utc"] = utc()
            evidence["fatal"] = fatal
            filename = f"{index:03d}_attempt{attempt}.json"
            save(raw_dir / filename, evidence)
            record["attempts"].append("raw/" + filename)
            if fatal:
                with lock:
                    stop_reasons.append(dict(slot=index, error=evidence.get("error", "VOID")))
                stop.set()
            if record["terminal_status"] != "ERROR" or not transient or attempt == 2:
                break
        print(f"OBSERVED slot={index:03d} {item['id']} {arm}{run_index + 1} {record['terminal_status']}", flush=True)
        return record

    with concurrent.futures.ThreadPoolExecutor(max_workers=config["workers"]) as pool:
        records = list(pool.map(generate, slots))
    outputs = {item["id"]: {arm: [None] * 3 for arm in ("U", "S")} for item in config["items"]}
    for record in records:
        outputs[record["id"]][record["arm"]][record["run_index"] - 1] = record["output"]
    save(run_dir / "call_log.json", records)
    save(run_dir / "outputs.json", outputs)
    validity = dict(status="OBSERVED", planned_calls=180, accounted_slots=len(records), terminal_status_counts=dict(collections.Counter(record["terminal_status"] for record in records)), nonempty_success_each_arm={arm: sum(record["arm"] == arm and record["terminal_status"] == "SUCCESS" for record in records) for arm in ("U", "S")}, length_finishes=sum(record.get("finish_reason") == "length" for record in records), fatal_errors=stop_reasons, hashes_match=check["hashes_match"])
    rule = config["validity_rule"]
    validity["valid"] = validity["accounted_slots"] == 180 and validity["hashes_match"] and validity["length_finishes"] <= rule["maximum_length_finishes"] and all(number >= rule["minimum_nonempty_success_each_arm"] for number in validity["nonempty_success_each_arm"].values())
    validity["interpretation"] = "eligible for frozen-rule interpretation" if validity["valid"] else "VOID: infrastructure-limited; literal scorer verdict retained"
    save(run_dir / "validity.json", validity)
    data = score_existing(config, run_dir / "scoring")
    manifest.update(finished_utc=utc(), terminal_status_counts=validity["terminal_status_counts"], valid=validity["valid"], outputs_sha256=digest(run_dir / "outputs.json"), call_log_sha256=digest(run_dir / "call_log.json"), literal_decision=data["summary"]["DECISION"])
    save(run_dir / "manifest.json", manifest)
    print("OBSERVED validity: " + json.dumps(validity), flush=True)
    print("DERIVED frozen scorer summary: " + json.dumps(data["summary"]), flush=True)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--run", action="store_true")
    group.add_argument("--rescore", action="store_true")
    args = parser.parse_args()
    config = protocol()
    checks = check_inputs(config, selftests=args.check)
    print("OBSERVED input checks: " + json.dumps({key: value for key, value in checks.items() if key != "input_sha256"}), flush=True)
    if args.run:
        assert not git("status", "--porcelain"), "commit the runner and inputs before generation"
        run(config, checks)
    elif args.rescore:
        data = score_existing(config, ROOT / "verification")
        assert data == json.loads((ROOT / "run/scoring/results.json").read_text()), "rescoring differs"
        print("OBSERVED: frozen scorer reproduces complete result JSON without any new reader call")


if __name__ == "__main__":
    main()
