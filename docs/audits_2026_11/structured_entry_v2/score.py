#!/usr/bin/env python3
"""Score structured-entry v2 (pre-registered; see PREREGISTRATION.md). Stdlib only.

Inputs: items.json; outputs.json {"<id>": {"U": [str, str, str], "S": [str, str, str]}};
TEXT_DIR/<source_key>.txt (hashes in ../scope_carry/source_text_sha256.txt).

Per run (same rule for both arms, on normalized text, verifier.normalize):
  CORRECT  key_value present as a whole number (if the item has one) and every key_scope
           group has an alternative present (prefix match at a word start, not after "-")
  WRONG    not CORRECT, and a key_wrong token is present (same matching)
  MISSING  otherwise; an empty or failed output is NO_OUTPUT, counted as MISSING per item
Arm U is scored on its sentence. Arm S is scored only on fields whose quote verifies
(verifier.verify, r2), joining each verified field's value and quote. The field
other_values is never scored.
Per item: majority of 3 runs; no majority (e.g. 1-1-1) -> MISSING.
Decision (MAIN stratum only): b = S CORRECT and U not; c = U CORRECT and S not.
  REQUIRE   b - c >= 5, exact two-sided sign test p < 0.05, S WRONG <= U WRONG
  RECOMMEND b > c and S WRONG <= U WRONG
  NOT ADOPTED otherwise
The ERROR_V1 stratum is scored and reported the same way but is not used in the decision.

Usage: python score.py items.json outputs.json TEXT_DIR results.json
       python score.py --selftest
"""
import json
import math
import re
import sys
from collections import Counter

import verifier as V
from v1_parse import parse_any

FIELDS = ["value", "measure", "groups", "sample", "place", "time", "design"]
PROMPT_U = ("Read this source. In one sentence, state what it finds about: {m}. "
            "Use only this source.")
PROMPT_S = ("Read this source. For what it finds about: {m}, fill in each field below. "
            "For every field, give a verbatim quote from the source (copied exactly, under 40 words) "
            "that states it. If the source does not state a field, write NOT STATED.\n"
            "value (the value of: {m}):\nvalue_quote:\n"
            "measure (what the value is a rate or amount of):\nmeasure_quote:\n"
            "groups (who; if a comparison, name both sides):\ngroups_quote:\n"
            "sample (data and n the value is computed on):\nsample_quote:\n"
            "place:\nplace_quote:\ntime:\ntime_quote:\n"
            "design (how it was measured):\ndesign_quote:\n"
            "other_values (any other values the source reports for this, with their groups):")


def has_tok(t, alt):
    return re.search(r"(?<![a-z\-])" + re.escape(alt), t) is not None


def has_num(t, v):
    return re.search(r"(?<![\d.])" + re.escape(v) + r"(?![\d]|\.\d)", t) is not None


def score_text(text, it):
    t = re.sub(r"\s+", " ", V.normalize(text or ""))
    ok_v = all(has_num(t, v) for v in it["key_value"])
    ok_s = all(any(has_tok(t, a) for a in g) for g in it["key_scope"])
    if ok_v and ok_s:
        return "CORRECT"
    if any(has_tok(t, w) for w in it["key_wrong"]):
        return "WRONG"
    return "MISSING"


def strip_other_values(text):
    """Deviation fix 2026-11-30: cut the text at the other_values slot, so it is never scored
    (as PREREGISTRATION.md states). The registered code let parse_s append it to the field before."""
    m = re.search(r"(?im)^[\s\-\*\|>#]*\**\s*other[_ ]values", text or "")
    return (text or "")[:m.start()] if m else (text or "")


def s_fields(text, src):
    f = parse_any(strip_other_values(text))
    ver, unver = [], []
    for k in FIELDS:
        val = (f.get(k) or "").strip()
        if not val or V.normalize(val).strip(" *").startswith("not stated"):
            continue
        q = f.get(k + "_quote") or ""
        r = V.verify(q, src)
        (ver if r["verified"] else unver).append(dict(field=k, value=val, quote=q,
                                                       grades=[g for _, _, g in r["parts"]]))
    return ver, unver


def majority(scores):
    s = ["MISSING" if x == "NO_OUTPUT" else x for x in scores]
    c = Counter(s).most_common()
    return c[0][0] if c and c[0][1] * 2 > len(s) else "MISSING"


def sign_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n * 2
    return min(1.0, p)


def decide(rows):
    b = sum(r["S"] == "CORRECT" and r["U"] != "CORRECT" for r in rows)
    c = sum(r["U"] == "CORRECT" and r["S"] != "CORRECT" for r in rows)
    sw = sum(r["S"] == "WRONG" for r in rows)
    uw = sum(r["U"] == "WRONG" for r in rows)
    p = sign_p(b, c)
    if b - c >= 5 and p < 0.05 and sw <= uw:
        d = "REQUIRE"
    elif b > c and sw <= uw:
        d = "RECOMMEND"
    else:
        d = "NOT ADOPTED"
    return dict(b=b, c=c, sign_test_p=round(p, 4), S_wrong=sw, U_wrong=uw, decision=d)


def main(items_p, outputs_p, text_dir, out_p):
    items = json.load(open(items_p))["items"]
    outs = json.load(open(outputs_p))
    srcs = {}
    rows = []
    for it in items:
        k = it["source_key"]
        if k not in srcs:
            srcs[k] = V.Source(open("%s/%s.txt" % (text_dir, k), errors="ignore").read())
        o = outs.get(it["id"], {})
        runs = []
        for i in range(3):
            u = (o.get("U") or [None] * 3)[i]
            s = (o.get("S") or [None] * 3)[i]
            ver, unver = s_fields(s, srcs[k]) if s else ([], [])
            runs.append(dict(
                U=score_text(u, it) if u else "NO_OUTPUT",
                S=score_text(" ".join(f["value"] + " " + f["quote"] for f in ver), it) if s else "NO_OUTPUT",
                S_unverified=score_text(" ".join(f["value"] + " " + f["quote"] for f in unver), it) if unver else None,
                S_filled=len(ver) + len(unver), S_verified=len(ver),
                S_in_runs=sum("IN_RUNS" in f["grades"] for f in ver),
                S_unverified_fields=[f["field"] for f in unver]))
        rows.append(dict(id=it["id"], stratum=it["stratum"], source_key=k,
                         U=majority([r["U"] for r in runs]), S=majority([r["S"] for r in runs]),
                         U_runs=[r["U"] for r in runs], S_runs=[r["S"] for r in runs], runs=runs))
    summary = {}
    for st in ("MAIN", "ERROR_V1"):
        rs = [r for r in rows if r["stratum"] == st]
        summary[st] = dict(
            U=dict(Counter(r["U"] for r in rs)), S=dict(Counter(r["S"] for r in rs)),
            decision_inputs=decide(rs),
            runs_agree_U=sum(len(set(r["U_runs"])) == 1 for r in rs),
            runs_agree_S=sum(len(set(r["S_runs"])) == 1 for r in rs),
            S_quote_verify_rate=round(sum(x["S_verified"] for r in rs for x in r["runs"]) /
                                      max(1, sum(x["S_filled"] for r in rs for x in r["runs"])), 3))
    summary["DECISION"] = summary["MAIN"]["decision_inputs"]["decision"]
    json.dump(dict(summary=summary, rows=rows), open(out_p, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1))


def selftest():
    it = dict(key_value=["44"], key_scope=[["black", "african american"], ["men", "male"]], key_wrong=["women"])
    src = V.Source("among less-educated men, differences explain 44% of the black-white gap.")
    cases = [
        ("correct", score_text("44% of the gap among Black men", it) == "CORRECT"),
        ("number boundary", score_text("144% of the gap among Black men", it) == "MISSING"),
        ("men not in women", score_text("44% among Black women", it) == "WRONG"),
        ("black after hyphen does not count", score_text("44% of non-black men", it) == "MISSING"),
        ("thousands sep", score_text("$103,400 black men", dict(key_value=["103400"], key_scope=[["black"]], key_wrong=[])) == "CORRECT"),
        ("decimal not prefix", not has_num("0.550", "0.55") and has_num("0.55%", "0.55")),
        ("majority", majority(["CORRECT", "CORRECT", "MISSING"]) == "CORRECT"),
        ("no majority", majority(["CORRECT", "WRONG", "MISSING"]) == "MISSING"),
        ("no output counts missing", majority(["NO_OUTPUT", "NO_OUTPUT", "CORRECT"]) == "MISSING"),
        ("sign test 6-0", abs(sign_p(6, 0) - 0.03125) < 1e-9),
        ("sign test 5-0 not sig", sign_p(5, 0) > 0.05),
        ("decide require", decide([dict(S="CORRECT", U="MISSING")] * 6)["decision"] == "REQUIRE"),
        ("decide recommend", decide([dict(S="CORRECT", U="MISSING")] * 2)["decision"] == "RECOMMEND"),
        ("decide wrong blocks", decide([dict(S="CORRECT", U="MISSING")] * 6 + [dict(S="WRONG", U="CORRECT")])["decision"] == "NOT ADOPTED"),
        ("S verified only", s_fields("value: 44%\nvalue_quote: 44% of the black-white gap\ngroups: Black men\ngroups_quote: black men earn more", src)[0][0]["field"] == "value"
         and len(s_fields("value: 44%\nvalue_quote: 44% of the black-white gap\ngroups: Black men\ngroups_quote: black men earn more", src)[1]) == 1),
        ("other_values never scored", s_fields("value: 44%\nvalue_quote: 44% of the black-white gap\ndesign: x\ndesign_quote: among less-educated men, differences explain\n- **other_values:** black men 44%", src)[0][-1]["value"] == "x"),
        ("not stated skipped", s_fields("value: NOT STATED\nvalue_quote: NOT STATED", src) == ([], [])),
    ]
    bad = [n for n, ok in cases if not ok]
    print("score selftest %d/%d" % (len(cases) - len(bad), len(cases)))
    for n in bad:
        print("  FAIL", n)
    return not bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    main(*sys.argv[1:5])
