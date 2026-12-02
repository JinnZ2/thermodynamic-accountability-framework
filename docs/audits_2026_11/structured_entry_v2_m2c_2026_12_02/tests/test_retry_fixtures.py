"""PROPOSED: known-answer retry fixtures RT-01..RT-10 (GPT-6.2 review, JinnZ2 ad93703, section 19).

Every fixture drives retry_policy.run_slot with the policy loaded from config.json,
a synthetic transport and a recording sleep. No reader call, no network, no real sleep.
Record fields checked against section 20 of the same review.
"""
import copy
import json
import pathlib
import sys
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import retry_policy as RP

CONFIG = json.loads((ROOT / "config.json").read_text())
POLICY = CONFIG["retry_policy"]
SECTION20_FIELDS = [
    "provider_error_code", "provider_error_message", "error_representation", "http_status", "fatal", "transient",
    "classification_rule_id", "matched_token_or_code", "retry_eligible", "retry_decision", "retry_suppression_reason",
    "attempt", "remaining_retry_allowance", "concurrency_config", "backoff_before_this_attempt", "backoff_after_this_attempt",
    "global_stop_state",
]


def resp(representation, **kw):
    base = dict(representation=representation, code=None, message=None, http_status=None, provider_retryable=None,
                exception_type=None, output=None, finish_reason=None, raw={"fixture": True})
    base.update(kw)
    return base


CONCURRENCY_BODY = resp("body", code="llm_concurrency_limit", message="LLM concurrent request limit exceeded")
SUCCESS = resp("success", output="The source finds X.")


class Script:
    """Transport that returns scripted responses in order and counts calls."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = 0

    def __call__(self, request, attempt):
        self.calls += 1
        return copy.deepcopy(self.responses[min(self.calls - 1, len(self.responses) - 1)])


class Sleeps:
    def __init__(self, hook=None):
        self.seconds = []
        self.hook = hook

    def __call__(self, seconds):
        self.seconds.append(seconds)
        if self.hook:
            self.hook()


def run(transport, policy=POLICY, stop=None, sleep=None, slot=0):
    return RP.run_slot(slot, {"fixture": True}, transport, policy, stop or RP.GlobalStop(), sleep or Sleeps(), CONFIG["concurrency"])


class RetryFixtures(unittest.TestCase):
    def assertSection20(self, record):
        for ev in record["attempts"]:
            for field in SECTION20_FIELDS:
                self.assertIn(field, ev, field)

    def test_RT01_body_concurrency_error_retryable(self):
        t = Script(CONCURRENCY_BODY, SUCCESS)
        record = run(t)
        first = record["attempts"][0]
        self.assertEqual(first["classification"], RP.RETRYABLE)
        self.assertEqual(first["classification_rule_id"], "T3_TOKEN")
        self.assertEqual(first["matched_token_or_code"], "concurren")
        self.assertEqual(first["error_representation"], "body")
        self.assertIsNone(first["http_status"])
        self.assertEqual(first["retry_decision"], "RETRY")
        self.assertEqual(record["terminal_status"], "SUCCESS")
        self.assertEqual(t.calls, 2)
        self.assertSection20(record)
        # The #103 classifier tokens would not have matched this error (documents the original failure).
        text = "llm_concurrency_limit llm concurrent request limit exceeded"
        self.assertFalse(any(w in text for w in ("rate", "timeout", "temporar", "overload", "server")))

    def test_RT02_http_429_exception_retryable(self):
        record = run(Script(resp("exception", http_status=429, exception_type="RateLimitError", message="Too Many Requests"), SUCCESS))
        first = record["attempts"][0]
        self.assertEqual(first["classification"], RP.RETRYABLE)
        self.assertEqual(first["classification_rule_id"], "T1_HTTP_STATUS")
        self.assertEqual(first["error_representation"], "exception")
        self.assertEqual(first["http_status"], 429)
        self.assertEqual(record["terminal_status"], "SUCCESS")
        self.assertSection20(record)

    def test_RT03_fatal_budget_stops_globally(self):
        # Message from WO-A3's first run; its details also contain "limit", so fatal precedence is exercised.
        stop = RP.GlobalStop()
        t = Script(resp("body", code="llm_single_call_budget_exceeded", message="LLM request exceeds single-call budget; single-call limit"))
        record = run(t, stop=stop, slot=7)
        first = record["attempts"][0]
        self.assertEqual(first["classification"], RP.FATAL_STOP)
        self.assertEqual(first["classification_rule_id"], "F3_TOKEN")
        self.assertEqual(first["matched_token_or_code"], "budget")
        self.assertEqual(first["retry_decision"], "FATAL_STOP")
        self.assertTrue(first["fatal"])
        self.assertFalse(first["transient"])
        self.assertEqual(record["terminal_status"], "ERROR_FATAL")
        self.assertTrue(stop.is_set())
        self.assertEqual(stop.trigger_slot, 7)
        self.assertEqual(t.calls, 1)
        self.assertEqual(run(Script(SUCCESS), stop=stop)["terminal_status"], "SKIPPED_STOP")

    def test_RT03b_platform_model_not_allowed_fatal(self):
        record = run(Script(resp("body", code="auth", message="model not allowed: x", provider_retryable=False)))
        self.assertEqual(record["attempts"][0]["classification_rule_id"], "F2_CODE")
        self.assertEqual(record["terminal_status"], "ERROR_FATAL")

    def test_RT04_successful_empty_no_retry(self):
        t = Script(resp("success", output="   "))
        record = run(t)
        self.assertEqual(record["attempts"][0]["retry_decision"], "NO_RETRY")
        self.assertEqual(record["attempts"][0]["classification_rule_id"], "S2_EMPTY")
        self.assertEqual(record["terminal_status"], "EMPTY")
        self.assertEqual(t.calls, 1)

    def test_RT05_successful_truncated_no_retry(self):
        t = Script(resp("success", output="partial answer", finish_reason="length"))
        record = run(t)
        self.assertEqual(record["attempts"][0]["retry_decision"], "NO_RETRY")
        self.assertEqual(record["attempts"][0]["classification_rule_id"], "S3_TRUNCATED")
        self.assertEqual(record["terminal_status"], "TRUNCATED")
        self.assertEqual(t.calls, 1)

    def test_RT06_unknown_body_error_unclassified_preserved(self):
        stop = RP.GlobalStop()
        t = Script(resp("body", code="weird_code", message="something unexpected", provider_retryable=False))
        record = run(t, stop=stop)
        first = record["attempts"][0]
        self.assertEqual(first["classification"], RP.UNCLASSIFIED)
        self.assertEqual(first["classification_rule_id"], "U1_NO_RULE_MATCHED")
        self.assertEqual(first["provider_error_code"], "weird_code")
        self.assertEqual(first["provider_error_message"], "something unexpected")
        self.assertFalse(first["fatal"])
        self.assertIn("not treated as permanent", first["retry_suppression_reason"])
        self.assertEqual(record["terminal_status"], "ERROR_UNCLASSIFIED")
        self.assertFalse(stop.is_set())  # unknown is not equated with fatal/permanent

    def test_RT07_global_stop_during_pending_retry(self):
        stop = RP.GlobalStop()
        # Another slot's fatal error arrives while this slot is in backoff before its retry.
        sleeps = Sleeps(hook=lambda: stop.set("FATAL:F3_TOKEN:budget", 41))
        t = Script(CONCURRENCY_BODY, SUCCESS)
        record = run(t, stop=stop, sleep=sleeps, slot=12)
        first = record["attempts"][0]
        self.assertEqual(first["retry_decision"], "RETRY_SUPPRESSED_FATAL_STOP")
        self.assertEqual(record["terminal_status"], "RETRY_SUPPRESSED_FATAL_STOP")
        self.assertEqual(record["suppressed_retry"]["slot"], 12)
        self.assertEqual(record["suppressed_retry"]["attempt"], 2)
        self.assertEqual(record["suppressed_retry"]["stop"]["trigger_slot"], 41)
        self.assertEqual(first["global_stop_state"]["trigger_slot"], 41)
        self.assertEqual(t.calls, 1)

    def test_RT08_retry_exhaustion_keeps_both_attempts(self):
        t = Script(CONCURRENCY_BODY, CONCURRENCY_BODY)
        record = run(t)
        self.assertEqual(len(record["attempts"]), 2)
        self.assertEqual([a["attempt"] for a in record["attempts"]], [1, 2])
        self.assertEqual(record["attempts"][0]["retry_decision"], "RETRY")
        self.assertEqual(record["attempts"][1]["retry_decision"], "RETRY_EXHAUSTED")
        self.assertEqual(record["attempts"][1]["remaining_retry_allowance"], 0)
        self.assertEqual(record["terminal_status"], "ERROR_RETRY_EXHAUSTED")
        self.assertIn(record["terminal_status"], RP.TRANSPORT_ERROR_TERMINALS)

    def test_RT09_config_controls_attempt_limit(self):
        self.assertEqual(POLICY["max_retries"], 1)
        for allowance in (0, 1, 3):
            policy = dict(POLICY, max_retries=allowance)
            t = Script(CONCURRENCY_BODY)
            record = run(t, policy=policy)
            self.assertEqual(t.calls, 1 + allowance)
            self.assertEqual(len(record["attempts"]), 1 + allowance)
            self.assertTrue(all(a["max_retries_config"] == allowance for a in record["attempts"]))
            self.assertEqual(record["terminal_status"], "ERROR_RETRY_EXHAUSTED")

    def test_RT10_bounded_backoff_recovers_capacity_limited_transport(self):
        clock = {"now": 0.0}
        lock = threading.Lock()

        class CapacityLimited:
            """Synthetic proxy: rejects any call within `recovery` seconds of the previous accepted call."""

            def __init__(self, recovery):
                self.recovery = recovery
                self.last = None
                self.calls = 0

            def __call__(self, request, attempt):
                with lock:
                    self.calls += 1
                    if self.last is not None and clock["now"] - self.last < self.recovery:
                        return copy.deepcopy(CONCURRENCY_BODY)
                    self.last = clock["now"]
                    return copy.deepcopy(SUCCESS)

        def advancing_sleep(seconds):
            clock["now"] += seconds
            sleeps.seconds.append(seconds)

        sleeps = Sleeps()
        proxy = CapacityLimited(recovery=20.0)
        statuses = []
        for slot in range(5):
            clock["now"] += 1.0  # sequential calls 1 s apart (concurrency 1)
            record = RP.run_slot(slot, {}, proxy, POLICY, RP.GlobalStop(), advancing_sleep, 1)
            statuses.append(record["terminal_status"])
        self.assertEqual(statuses, ["SUCCESS"] * 5)  # every rejection recovered after one backoff
        self.assertTrue(all(s == POLICY["backoff_seconds"] for s in sleeps.seconds))
        self.assertTrue(all(s <= POLICY["backoff_max_seconds"] for s in sleeps.seconds))
        # Immediate repetition (zero backoff) does not resolve the limit.
        clock["now"] = 0.0
        proxy2 = CapacityLimited(recovery=20.0)
        RP.run_slot(0, {}, proxy2, dict(POLICY, backoff_seconds=0), RP.GlobalStop(), lambda s: None, 1)
        record = RP.run_slot(1, {}, proxy2, dict(POLICY, backoff_seconds=0), RP.GlobalStop(), lambda s: None, 1)
        self.assertEqual(record["terminal_status"], "ERROR_RETRY_EXHAUSTED")
        # Backoff growth is capped by backoff_max_seconds.
        self.assertEqual(RP.backoff_for(10, POLICY), POLICY["backoff_max_seconds"])


if __name__ == "__main__":
    unittest.main(verbosity=2)


class TransportParserFixture(unittest.TestCase):
    """RT-P: the real pplx transport parser on stdout shapes OBSERVED in pre-registration probes (no call made)."""

    def parse(self, stdout, returncode=0, stderr=""):
        import subprocess
        import run_experiment as R

        class Proc:
            pass

        proc = Proc()
        proc.stdout, proc.returncode, proc.stderr = stdout, returncode, stderr
        original = subprocess.run
        subprocess.run = lambda *a, **k: proc
        try:
            return R.pplx_transport({"instruction": "i", "output_schema": {}, "model": "m", "max_tokens": 1, "timeout_seconds": 1, "input": {}}, 1)
        finally:
            subprocess.run = original

    def test_success_shape(self):
        r = self.parse('{"index":0,"input":{},"results":[{"result":{"answer":"TRANSPORT_OK"},"error":null}],"cost_usd":0.0047}\n')
        self.assertEqual((r["representation"], r["output"]), ("success", "TRANSPORT_OK"))

    def test_model_not_allowed_shape_is_fatal(self):
        r = self.parse('{"index":0,"input":{},"results":[{"result":null,"error":{"code":"auth","message":"model not allowed: not-a-model","retryable":false}}],"cost_usd":0.0}\n')
        self.assertEqual(RP.classify(r, POLICY)[0], RP.FATAL_STOP)

    def test_schema_server_error_is_unclassified_not_transient(self):
        # code "server" would have matched #103's transient token list; here it is a deterministic schema error.
        r = self.parse('{"index":0,"input":{},"results":[{"result":null,"error":{"code":"server","message":"output_config.format.schema: For \'object\' type, \'additionalProperties\' must be explicitly set to false","retryable":false}}],"cost_usd":0.0}\n')
        self.assertEqual(RP.classify(r, POLICY)[:2], (RP.UNCLASSIFIED, "U1_NO_RULE_MATCHED"))

    def test_cli_error_shape_is_exception_path(self):
        r = self.parse('{"error":{"code":"ARGUMENT_ERROR","message":"bad args","command":"llm.extract"}}\n', returncode=2)
        self.assertEqual((r["representation"], r["code"]), ("exception", "ARGUMENT_ERROR"))
