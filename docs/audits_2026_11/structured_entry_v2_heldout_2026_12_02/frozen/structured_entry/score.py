#!/usr/bin/env python3
"""Score the structured-entry test (pre-registered; see PREREGISTRATION.md). Stdlib only.

Inputs:
  items.json                      items, measurands, answer keys (fixed before the run)
  outputs.json                    raw extractor outputs, {"<id>": {"U": str, "S": str}}
  TEXT_DIR/<source_key>.txt       saved source texts (hashes in ../scope_carry/source_text_sha256.txt)

Scoring (same rule for both arms):
  CORRECT  every key_require group has at least one alternative present
  WRONG    not CORRECT, and some key_wrong token is present
  MISSING  otherwise
Arm U is scored on its whole sentence. Arm S is scored only on the fields whose quote
VERIFIES against the saved source text; a field with an unverified quote is dropped.
A quote VERIFIES if, after normalization, it is a substring of the source, or at least
80% of its 5-word shingles appear in the source (tolerates PDF column breaks).
Unverified fields are also scored on their own and reported, but not counted.

Usage: python score.py items.json outputs.json TEXT_DIR results.json
"""
import json
import re
import sys

PROMPT_U = ("Read this source. In one sentence, state what it finds about: {m}. "
            "Use only this source.")
PROMPT_S = ("Read this source. For what it finds about: {m}, fill in each field below. "
            "For every field, give a verbatim quote from the source (copied exactly, under 40 words) "
            "that states it. If the source does not state a field, write NOT STATED.\n"
            "value:\nvalue_quote:\nmeasure (what the value is a rate or amount of):\nmeasure_quote:\n"
            "groups (who; if a comparison, name both sides):\ngroups_quote:\n"
            "sample (data and n the value is computed on):\nsample_quote:\n"
            "place:\nplace_quote:\ntime:\ntime_quote:\n"
            "design (how it was measured):\ndesign_quote:")
FIELDS = ["value", "measure", "groups", "sample", "place", "time", "design"]


def norm(s):
    s = s.lower()
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'),
                 ("\u2014", "-"), ("\u2013", "-"), ("\u2212", "-"), ("\u00a0", " ")):
        s = s.replace(a, b)
    s = re.sub(r"-\s*\n\s*", "", s)
    s = re.sub(r"[\*`_]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def verifies(quote, src_norm):
    q = norm(quote).strip(" \"'.")
    if not q or q.startswith("not stated") or len(q.split()) < 3:
        return False
    if q in src_norm:
        return True
    w = q.split()
    if len(w) < 5:
        return False
    sh = [" ".join(w[i:i + 5]) for i in range(len(w) - 4)]
    return sum(s in src_norm for s in sh) / len(sh) >= 0.8


def parse_s(text):
    out = {}
    lines = text.splitlines()
    cur = None
    for ln in lines:
        m = re.match(r"^\s*[\-\*]*\s*\**\s*([a-z_ ]+?)(?:\s*\([^)]*\))?\s*\**\s*:\s*\**\s*(.*)$", ln, re.I)
        if m and m.group(1).strip().lower().replace(" ", "_") in FIELDS + [f + "_quote" for f in FIELDS]:
            cur = m.group(1).strip().lower().replace(" ", "_")
            out[cur] = m.group(2).strip()
        elif cur and ln.strip():
            out[cur] = (out[cur] + " " + ln.strip()).strip()
    return out


def score_text(t, item):
    t = norm(t)
    if all(any(a in t for a in grp) for grp in item["key_require"]):
        return "CORRECT"
    if any(w in t for w in item["key_wrong"]):
        return "WRONG"
    return "MISSING"


def main(items_p, outputs_p, text_dir, out_p):
    items = json.load(open(items_p))["items"]
    outs = json.load(open(outputs_p))
    res = []
    for it in items:
        o = outs.get(it["id"], {})
        src = norm(open("%s/%s.txt" % (text_dir, it["source_key"]), errors="ignore").read())
        u = o.get("U", "")
        s_fields = parse_s(o.get("S", ""))
        ver, unver = [], []
        for f in FIELDS:
            val = s_fields.get(f, "")
            q = s_fields.get(f + "_quote", "")
            if not val or norm(val).startswith("not stated"):
                continue
            (ver if verifies(q, src) else unver).append((f, val, q))
        s_text = " ".join("%s %s" % (v, q) for _, v, q in ver)
        res.append(dict(
            id=it["id"], role=it["role"],
            U_score=score_text(u, it) if u else "NO_OUTPUT",
            S_score=score_text(s_text, it) if o.get("S") else "NO_OUTPUT",
            S_unverified_score=score_text(" ".join("%s %s" % (v, q) for _, v, q in unver), it) if unver else None,
            S_fields_filled=len(ver) + len(unver), S_fields_verified=len(ver),
            S_unverified_fields=[f for f, _, _ in unver]))
    summary = {}
    for role in ("ERROR", "CONFIRMED"):
        rs = [r for r in res if r["role"] == role]
        for arm in ("U", "S"):
            c = [r[arm + "_score"] for r in rs]
            summary["%s:%s" % (role, arm)] = {k: c.count(k) for k in ("CORRECT", "WRONG", "MISSING", "NO_OUTPUT")}
        filled = sum(r["S_fields_filled"] for r in rs)
        summary["%s:S_quote_verify_rate" % role] = round(sum(r["S_fields_verified"] for r in rs) / filled, 3) if filled else None
    json.dump({"summary": summary, "results": res}, open(out_p, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
