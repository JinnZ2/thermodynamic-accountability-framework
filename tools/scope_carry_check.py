#!/usr/bin/env python3
"""Scope-carry check (SCC v0.1, PROPOSED). Co-authored. CC0. Stdlib only.

Question: does a claim carry its scope (who, where, when, which sample) with it, and does
the source state that scope in the same place it states the claim?

Two rules, both lexical and mechanical. Neither one judges whether the claim is true.

  Rule A, completeness (claim text only):
    A1 COMPARISON_ONE_SIDED: comparative language with fewer than two distinct group tokens.
    A2 VALUE_WITHOUT_WHO:    a value with no group or sample token.
    A3 VALUE_WITHOUT_WHEN:   a value with no time or sample token.
    A4 UNANCHORED:           no value and no group/place token, so nothing can be checked.

  Rule B, co-location (claim vs source text):
    The anchor is the claim's first value token, or its first group/place token if it has
    no value. A window is the sentence containing one occurrence of the anchor (primary,
    W0), or that sentence plus one on each side (secondary, W1). B passes if any single window contains every group, place,
    time and sample token in the claim (synonyms allowed, fixed in LEXICON).
    B1 ANCHOR_NOT_IN_SOURCE
    B2 SCOPE_NOT_COLOCATED:<tokens missing from the best window>

A claim is FLAGGED if any A or B flag fires. Pre-registration and pass conditions are in
docs/audits_2026_11/scope_carry/PREREGISTRATION.md.

Usage:
  python tools/scope_carry_check.py --selftest
  python tools/scope_carry_check.py --run ITEMS.json TEXT_DIR OUT.json
"""
import json
import re
import sys

# ---------------------------------------------------------------- lexicon (fixed in prereg)
GROUP = {
    "black": ["black"], "white": ["white"], "latino": ["latino", "hispanic"],
    "non-black": ["non-black", "nonblack"], "asian": ["asian"],
    "aian": ["aian", "american indian", "alaska native"],
    "men": ["men", "male", "males"], "women": ["women", "female", "females"],
    "adults": ["adults", "adult"], "children": ["children", "child"],
    "parents": ["parents", "parent"], "defendants": ["defendants", "defendant"],
    "firms": ["firms", "companies", "corporations"], "respondents": ["respondents"],
    "applicants": ["applicants", "testers"], "non-filers": ["non-filers", "nonfilers", "do not file"],
    "citizens": ["citizens", "citizen"], "siblings": ["sibling", "siblings"],
    "imprisoned": ["imprisoned", "prisoners", "imprisonment"], "jail": ["jail", "jailed"],
}
PLACE = {
    "us": ["u.s.", "united states", "us ", "nationwide", "national"], "milwaukee": ["milwaukee"],
    "new york city": ["new york city", "nyc"], "charlotte": ["charlotte"], "san jose": ["san jose"],
    "north carolina": ["north carolina"], "ohio": ["ohio"], "reservation": ["reservation"],
    "alaska": ["alaska"],
}
SAMPLE_PAT = r"\bcohorts?\b|\bsample\b|\bage \d+\b|\bages \d+|\bn ?[=>]|\bmillion children\b|\bsurvey\b"
TIME_PAT = r"\b(19|20)\d\d\b|\byearend\b|\bmidyear\b"
VALUE_PAT = r"\$\d[\d,\.]*\s?[MBK]?\b|\d[\d,]*\.?\d*\s?%|\b\d{1,3}(?:,\d{3})+\b|\b\d+\s?per 100,000|\b\d+:\d+\b|\b\d+\.\d+\b"
COMPARATIVE_PAT = r"\bvs\.?\b|\bversus\b|\bthan\b|\bgap\b|\bdifference\b|\bpenalty\b|\bonly\b|\bdouble\b|\btimes\b|\bracial\b"


def _norm(s):
    s = s.lower().replace("\u2019", "'").replace("\u2014", " - ").replace("\u2013", "-")
    return re.sub(r"\s+", " ", s)


def _value_forms(v):
    """Equivalent spellings of a value token: 60% ~ 60 percent; $267,000 ~ 267,000; $282.7M ~ 282.7 million."""
    v = v.strip()
    forms = {v.lower()}
    m = re.match(r"^\$?([\d,\.]+)\s?([MBK]?)$", v, re.I)
    if v.endswith("%"):
        n = v[:-1].strip()
        forms |= {n + "%", n + " percent", n + " %"}
    elif m:
        n, unit = m.group(1), m.group(2).upper()
        forms |= {n, "$" + n}
        if unit == "M":
            forms |= {n + " million", "$" + n + " million"}
        if unit == "B":
            forms |= {n + " billion", "$" + n + " billion"}
    if ":" in v:
        a, b = v.split(":")
        forms |= {"$%s for every $%s" % (a, b)}
    m2 = re.match(r"^(\d+)\s?per 100,000$", v, re.I)
    if m2:
        forms |= {m2.group(1) + " per 100,000"}
    return {f.lower() for f in forms}


def extract(claim):
    t = " " + _norm(claim) + " "
    groups = [k for k, syn in GROUP.items() if any(re.search(r"(?<![a-z-])" + re.escape(s) + r"(?![a-z])", t) for s in syn)]
    if "non-black" in groups and "black" in groups:
        # "non-black" contains "black"; only count bare black if it appears outside "non-black"
        if not re.search(r"(?<!non-)(?<![a-z])black", t):
            groups.remove("black")
    places = [k for k, syn in PLACE.items() if any(s in t for s in syn)]
    times = sorted(set(m.group(0) for m in re.finditer(TIME_PAT, t)))
    samples = sorted(set(m.group(0).strip() for m in re.finditer(SAMPLE_PAT, t)))
    values = [m.group(0).strip() for m in re.finditer(VALUE_PAT, claim)]
    values = [v for v in values if not re.fullmatch(r"(19|20)\d\d", v)]
    comparative = bool(re.search(COMPARATIVE_PAT, t))
    return {"groups": groups, "places": places, "times": times, "samples": samples,
            "values": values, "comparative": comparative}


def rule_a(f):
    flags = []
    if f["comparative"] and len(f["groups"]) < 2:
        flags.append("A1_COMPARISON_ONE_SIDED")
    if f["values"] and not (f["groups"] or f["samples"]):
        flags.append("A2_VALUE_WITHOUT_WHO")
    if f["values"] and not (f["times"] or f["samples"]):
        flags.append("A3_VALUE_WITHOUT_WHEN")
    if not f["values"] and not (f["groups"] or f["places"]):
        flags.append("A4_UNANCHORED")
    return flags


def _sentences(text):
    text = re.sub(r"\s+", " ", text)
    return [s for s in re.split(r"(?<=[\.\?\!])\s+(?=[A-Z\"\(\[0-9])|\n", text) if s.strip()]


def _present(token_key, kind, window):
    if kind == "group":
        return any(re.search(r"(?<![a-z-])" + re.escape(s) + r"(?![a-z])", window) for s in GROUP[token_key])
    if kind == "place":
        return any(s in window for s in PLACE[token_key])
    return token_key.lower() in window


def rule_b(f, source_text, radius=0):
    if f["values"]:
        anchor_forms = _value_forms(f["values"][0])
    elif f["groups"]:
        anchor_forms = set(GROUP[f["groups"][0]])
    elif f["places"]:
        anchor_forms = set(PLACE[f["places"][0]])
    else:
        return ["B1_ANCHOR_NOT_IN_SOURCE"], None
    sents = [_norm(s) for s in _sentences(source_text)]
    need = [(g, "group") for g in f["groups"]] + [(p, "place") for p in f["places"]] + \
           [(t, "time") for t in f["times"]] + [(s, "sample") for s in f["samples"]]
    best_missing, best_window = None, None
    for i, s in enumerate(sents):
        if not any(a in s for a in anchor_forms):
            continue
        window = " " + " ".join(sents[max(0, i - radius): i + radius + 1]) + " "
        missing = [k for k, kind in need if not _present(k, kind, window)]
        if best_missing is None or len(missing) < len(best_missing):
            best_missing, best_window = missing, window
        if not missing:
            return [], window[:600]
    if best_missing is None:
        return ["B1_ANCHOR_NOT_IN_SOURCE"], None
    return ["B2_SCOPE_NOT_COLOCATED:" + ",".join(best_missing)], best_window[:600]


def check(claim, source_text=None, radius=0):
    f = extract(claim)
    flags = rule_a(f)
    window = None
    if source_text is not None:
        b, window = rule_b(f, source_text, radius)
        flags += b
    return {"fields": f, "flags": flags, "flagged": bool(flags), "best_window": window}


def run(items_path, text_dir, out_path):
    items = json.load(open(items_path))["items"]
    out = []
    for it in items:
        path = "%s/%s.txt" % (text_dir, it["source_key"])
        try:
            src = open(path, errors="ignore").read()
        except OSError:
            out.append(dict(id=it["id"], status="UNREADABLE", flags=[], flagged=None))
            continue
        r = check(it["claim"], src, 0)
        r1 = check(it["claim"], src, 1)
        out.append(dict(id=it["id"], role=it["role"], claim=it["claim"], status="CHECKED", **r,
                        w1_flags=r1["flags"], w1_flagged=r1["flagged"]))
    json.dump({"results": out}, open(out_path, "w"), indent=1, ensure_ascii=False)
    return out


def selftest():
    # Synthetic cases only. None of the audited claims is used here.
    src = ("In 2019, the rate for women aged 30 was 12% in Springfield. "
           "The rate for men in the same cohort was 20%. Firms in the sample numbered 1,500.")
    cases = [
        ("comparison names one side", "A1_COMPARISON_ONE_SIDED" in check("Gap only for women")["flags"]),
        ("comparison names two sides", "A1_COMPARISON_ONE_SIDED" not in check("Gap for women vs men")["flags"]),
        ("value without who", "A2_VALUE_WITHOUT_WHO" in check("Rate is 12%, 2019")["flags"]),
        ("value without when", "A3_VALUE_WITHOUT_WHEN" in check("Rate for women is 12%")["flags"]),
        ("unanchored", "A4_UNANCHORED" in check("Studies miss some people")["flags"]),
        ("co-located passes", check("Rate for women 12%, 2019", src)["flags"] == []),
        ("wrong group not co-located (W0)", any(f.startswith("B2") and "men" in f
                                                for f in check("Rate for men 12%, 2019", src)["flags"])),
        ("W1 limit: neighbour sentence supplies the group", check("Rate for men 12%, 2019", src, 1)["flags"] == []),
        ("anchor missing", "B1_ANCHOR_NOT_IN_SOURCE" in check("Rate for women 13%, 2019", src)["flags"]),
        ("percent spelling", check("Rate for women 12%, 2019", src.replace("12%", "12 percent"))["flags"] == []),
        ("value forms", "60 percent" in _value_forms("60%") and "282.7 million" in _value_forms("$282.7M")),
        ("non-black is not black", extract("Black vs non-Black defendants")["groups"].count("non-black") == 1
         and "black" in extract("Black vs non-Black defendants")["groups"]),
        ("non-black alone", "black" not in extract("non-Black defendants")["groups"]),
    ]
    bad = [n for n, ok in cases if not ok]
    print("scope_carry_check selftest %d/%d" % (len(cases) - len(bad), len(cases)))
    for n in bad:
        print("  FAIL", n)
    return not bad


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if "--run" in sys.argv:
        i = sys.argv.index("--run")
        run(sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3])
        sys.exit(0)
    print(__doc__)
