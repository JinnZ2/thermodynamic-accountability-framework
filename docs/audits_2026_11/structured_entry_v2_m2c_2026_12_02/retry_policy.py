#!/usr/bin/env python3
"""PROPOSED: WO-M2c retry classifier and per-slot attempt loop.

PREREGISTRATION.md and config.json are normative. This module has no network code:
the transport, the sleep function and the global stop object are injected, so the
fixtures RT-01..RT-10 (tests/test_retry_fixtures.py) exercise exactly the code path
the real run uses.

A transport is a callable(request, attempt) -> dict with keys:
  representation   "body" | "exception" | "success"
  code             provider error code or None
  message          provider error message or None
  http_status      int or None (VOID when the transport does not expose it)
  provider_retryable  bool or None (as reported by the provider, recorded, see rule T4)
  exception_type   str or None
  output           str or None (reader text on success)
  finish_reason    str or None (VOID when the transport does not expose it)
  raw              anything JSON-serialisable (preserved verbatim)
"""
import datetime
import threading

FATAL_STOP = "FATAL_STOP"
RETRYABLE = "RETRYABLE"
NO_RETRY = "NO_RETRY"
UNCLASSIFIED = "UNCLASSIFIED"

# Transport-error terminal statuses counted by the stop rule.
TRANSPORT_ERROR_TERMINALS = ("ERROR_RETRY_EXHAUSTED", "ERROR_UNCLASSIFIED", "ERROR_FATAL", "RETRY_SUPPRESSED_FATAL_STOP")


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


class GlobalStop:
    """Thread-safe stop flag that remembers what set it (fatal slot or stop rule)."""

    def __init__(self):
        self._event = threading.Event()
        self._lock = threading.Lock()
        self.reason = None
        self.trigger_slot = None

    def set(self, reason, trigger_slot):
        with self._lock:
            if not self._event.is_set():
                self.reason = reason
                self.trigger_slot = trigger_slot
                self._event.set()

    def is_set(self):
        return self._event.is_set()

    def state(self):
        return {"set": self.is_set(), "reason": self.reason, "trigger_slot": self.trigger_slot}


def classify(resp, policy):
    """Return (classification, rule_id, matched). Fatal rules are checked before transient rules."""
    rep = resp.get("representation")
    if rep == "success":
        output = resp.get("output")
        if resp.get("finish_reason") == "length":
            return NO_RETRY, "S3_TRUNCATED", "finish_reason=length"
        if output is not None and str(output).strip():
            return NO_RETRY, "S1_SUCCESS", None
        return NO_RETRY, "S2_EMPTY", None
    code = str(resp.get("code") or "")
    message = str(resp.get("message") or "")
    text = (code + " " + message).lower()
    status = resp.get("http_status")
    if status is not None and status in policy["fatal_http_status"]:
        return FATAL_STOP, "F1_HTTP_STATUS", str(status)
    if code and code.lower() in policy["fatal_codes"]:
        return FATAL_STOP, "F2_CODE", code
    for token in policy["fatal_tokens"]:
        if token in text:
            return FATAL_STOP, "F3_TOKEN", token
    if status is not None and (status in policy["transient_http_status"] or status >= policy["transient_http_status_min_5xx"]):
        return RETRYABLE, "T1_HTTP_STATUS", str(status)
    if resp.get("exception_type") in policy["transient_exception_types"]:
        return RETRYABLE, "T2_EXCEPTION_TYPE", resp.get("exception_type")
    for token in policy["transient_tokens"]:
        if token in text:
            return RETRYABLE, "T3_TOKEN", token
    if resp.get("provider_retryable") is True:
        return RETRYABLE, "T4_PROVIDER_RETRYABLE", "retryable=true"
    return UNCLASSIFIED, "U1_NO_RULE_MATCHED", None


def backoff_for(retry_number, policy):
    """Bounded backoff in seconds before retry number `retry_number` (1-based)."""
    seconds = policy["backoff_seconds"] * (policy["backoff_multiplier"] ** (retry_number - 1))
    return min(seconds, policy["backoff_max_seconds"])


def run_slot(slot_id, request, transport, policy, stop, sleep, concurrency):
    """Run one slot. Returns the slot record with every attempt preserved in order."""
    max_retries = int(policy["max_retries"])  # read from config, never hard-coded
    max_attempts = 1 + max_retries
    record = {"slot": slot_id, "attempts": [], "terminal_status": None, "output": None, "suppressed_retry": None}
    if stop.is_set():
        record["terminal_status"] = "SKIPPED_STOP"
        record["skip_reason"] = stop.state()
        return record
    attempt = 1
    pending_backoff = None
    while True:
        started = utc()
        resp = transport(request, attempt)
        classification, rule, matched = classify(resp, policy)
        remaining = max_attempts - attempt
        ev = {
            "slot": slot_id,
            "attempt": attempt,
            "started_utc": started,
            "finished_utc": utc(),
            "provider_error_code": resp.get("code"),
            "provider_error_message": resp.get("message"),
            "error_representation": resp.get("representation") if resp.get("representation") != "success" else None,
            "http_status": resp.get("http_status"),
            "provider_retryable": resp.get("provider_retryable"),
            "exception_type": resp.get("exception_type"),
            "fatal": classification == FATAL_STOP,
            "transient": classification == RETRYABLE,
            "classification": classification,
            "classification_rule_id": rule,
            "matched_token_or_code": matched,
            "retry_eligible": classification == RETRYABLE,
            "retry_decision": None,
            "retry_suppression_reason": None,
            "remaining_retry_allowance": remaining,
            "max_retries_config": max_retries,
            "concurrency_config": concurrency,
            "backoff_before_this_attempt": pending_backoff,
            "backoff_after_this_attempt": None,
            "global_stop_state": stop.state(),
            "output": resp.get("output"),
            "finish_reason": resp.get("finish_reason"),
            "injected": bool(resp.get("injected")),
            "raw": resp.get("raw"),
        }
        record["attempts"].append(ev)
        if classification == FATAL_STOP:
            ev["retry_decision"] = "FATAL_STOP"
            ev["retry_suppression_reason"] = "fatal classification takes precedence"
            stop.set("FATAL:" + rule + ":" + str(matched), slot_id)
            ev["global_stop_state"] = stop.state()
            record["terminal_status"] = "ERROR_FATAL"
            break
        if classification == NO_RETRY:
            ev["retry_decision"] = "NO_RETRY"
            ev["retry_suppression_reason"] = "successful response (" + rule + ")"
            record["terminal_status"] = {"S1_SUCCESS": "SUCCESS", "S2_EMPTY": "EMPTY", "S3_TRUNCATED": "TRUNCATED"}[rule]
            record["output"] = resp.get("output")
            record["finish_reason"] = resp.get("finish_reason")
            break
        if classification == UNCLASSIFIED:
            ev["retry_decision"] = "NO_RETRY"
            ev["retry_suppression_reason"] = "UNCLASSIFIED: no fatal or transient rule matched; preserved for review, not treated as permanent"
            record["terminal_status"] = "ERROR_UNCLASSIFIED"
            break
        # RETRYABLE
        if remaining <= 0:
            ev["retry_decision"] = "RETRY_EXHAUSTED"
            ev["retry_suppression_reason"] = "retry allowance from config exhausted (max_retries=%d)" % max_retries
            record["terminal_status"] = "ERROR_RETRY_EXHAUSTED"
            break
        if stop.is_set():
            ev["retry_decision"] = "RETRY_SUPPRESSED_FATAL_STOP"
            ev["retry_suppression_reason"] = "global stop set before backoff"
            record["terminal_status"] = "RETRY_SUPPRESSED_FATAL_STOP"
            record["suppressed_retry"] = {"slot": slot_id, "attempt": attempt + 1, "stop": stop.state()}
            break
        wait = backoff_for(attempt, policy)
        ev["backoff_after_this_attempt"] = {"seconds": wait, "condition": "RETRYABLE via " + rule}
        sleep(wait)
        if stop.is_set():
            ev["retry_decision"] = "RETRY_SUPPRESSED_FATAL_STOP"
            ev["retry_suppression_reason"] = "global stop set during backoff"
            ev["global_stop_state"] = stop.state()
            record["terminal_status"] = "RETRY_SUPPRESSED_FATAL_STOP"
            record["suppressed_retry"] = {"slot": slot_id, "attempt": attempt + 1, "stop": stop.state()}
            break
        ev["retry_decision"] = "RETRY"
        pending_backoff = ev["backoff_after_this_attempt"]
        attempt += 1
    return record
