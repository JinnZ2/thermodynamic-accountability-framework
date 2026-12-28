"""
reasoning_trace_check.py -- PRT v0.1 check 6: reasoning-trace checker for text.

Co-authored. CC0. Stdlib only, Python 3.9+. Status: PROPOSED
(spec: docs/position_reasoning_v0.1.md section 6).

Reads prose or a model answer and flags sentences that
  CONVERSION   convert money to energy (or energy to money)
  COMPARISON   compare outcomes across positions (race, birthplace, class, ...)
  AVERAGE      state an average / per-capita / national rate
  GENERALIZE   carry a result to "everyone", "nationally", "in general"
without the declarations PRT asks for: position, scope, hops, coverage,
spread.

A declaration can be written as a tag anywhere in the sentence:
    [PRT position=...; scope=...; hops=...; coverage=...; spread=...]
Lexical cues also count (a year, "cohort", "sample", "measured in", "range").

LIMITS: lexical matching. It misses paraphrases and flags some sentences that
are fine. A flag is a prompt to check that step, not a verdict on the text.

USAGE
  python tools/reasoning_trace_check.py FILE [FILE ...]   report flags
  python tools/reasoning_trace_check.py -                 read stdin
  python tools/reasoning_trace_check.py --strict FILE     exit 1 if flagged
  python tools/reasoning_trace_check.py --selftest
"""
import re
import sys
from typing import Dict, List

MONEY = r"(\$\s?\d|\bdollars?\b|\bUSD\b|\bincome\b|\bwages?\b|\bwealth\b|\bearnings\b|\bmoney\b)"
ENERGY = r"(\bMJ\b|\bkWh\b|\bjoules?\b|\benergy\b|\bcalories?\b|\bkcal\b)"
GROUP = (r"(\bBlack\b|\bwhite\b|\bLatin[oax]\b|\bHispanic\b|\bNative\b|\bIndigenous\b|\breservations?\b|"
         r"\btribal\b|\blow-income\b|\bpoor\b|\bworking[- ]class\b|\bmiddle[- ]class\b|\bupper[- ]class\b|"
         r"\bwealthy\b|\brich\b|\brural\b|\burban\b|\bimmigrants?\b|\bborn (?:into|on|in)\b)")
COMPARE = r"(\bthan\b|\bvs\.?\b|\bversus\b|\bcompared\b|\bgap\b|\bhigher\b|\blower\b|\b\d+(?:\.\d+)?\s?(?:x|times)\b|\bdisparit)"
AVERAGE = r"(\baverage\b|\bmean\b|\bper[- ]capita\b|\bnational rate\b|\btypical\b|\bmedian\b)"
GENERAL = r"(\bfor everyone\b|\bfor all\b|\ball Americans\b|\bnationally\b|\bin general\b|\buniversally\b|\bapplies to\b|\bgenerali[sz])"

TAG = re.compile(r"\[PRT\s+([^\]]*)\]", re.I)
CUES = {
    "position": r"(\bfor (?:households|people|workers|families|children|adults|men|women)\b|\bborn\b|\bposition\b)",
    "scope": r"(\b(?:19|20)\d\d\b|\bcohort\b|\bsample\b|\bmeasured (?:in|for|among)\b|\bsurvey\b|\bstudy\b|\bn\s?=\s?\d)",
    "spread": r"(\brange\b|\bspread\b|\bstandard deviation\b|\bSD\b|\bpercentiles?\b|\bquintiles?\b|\bIQR\b|\bmin\b|\bmax\b|\bdistribution\b|\bby (?:group|position)\b)",
    "hops": r"(\bhop\b|\btransferred from\b|\bapplied from\b|\bextrapolat|\bassum(?:ed|ing) the same\b)",
    "coverage": r"(\bcoverage\b|\bexclud|\bundercount|\bnot (?:in|covered by) the (?:data|sample)\b)",
}
NEEDS = {
    "CONVERSION": ("position", "scope"),
    "COMPARISON": ("scope", "coverage"),
    "AVERAGE": ("spread",),
    "GENERALIZE": ("hops", "scope"),
}


def _has(rx: str, s: str) -> bool:
    return re.search(rx, s, re.I) is not None


def declared(sentence: str) -> Dict[str, bool]:
    tags = {}
    for m in TAG.finditer(sentence):
        for part in m.group(1).split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                tags[k.strip().lower()] = bool(v.strip())
    return {k: tags.get(k, False) or _has(rx, TAG.sub("", sentence)) for k, rx in CUES.items()}


def kinds(sentence: str) -> List[str]:
    s = TAG.sub("", sentence)
    out = []
    if _has(MONEY, s) and _has(ENERGY, s):
        out.append("CONVERSION")
    if _has(GROUP, s) and _has(COMPARE, s):
        out.append("COMPARISON")
    if _has(AVERAGE, s):
        out.append("AVERAGE")
    if _has(GENERAL, s):
        out.append("GENERALIZE")
    return out


def sentences(text: str):
    """Split on . ? ! followed by whitespace, on blank lines, and per list/table line."""
    for start, block in _blocks(text):
        for part in re.split(r"(?<=[.?!])\s+", block):
            if part.strip():
                yield start, part.strip()


def _blocks(text: str):
    buf, start = [], 1
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        item = line.startswith(("-", "*", "#", "|")) or re.match(r"\d+\.\s", line)
        if not line or item:
            if buf:
                yield start, " ".join(buf)
                buf = []
            if item:
                yield n, line
            continue
        if not buf:
            start = n
        buf.append(line)
    if buf:
        yield start, " ".join(buf)


def check(text: str) -> List[dict]:
    flags = []
    for ln, s in sentences(text):
        ks = kinds(s)
        if not ks:
            continue
        d = declared(s)
        for k in ks:
            missing = [n for n in NEEDS[k] if not d[n]]
            if missing:
                flags.append({"line": ln, "kind": k, "missing": missing, "text": s[:160]})
    return flags


def selftest() -> bool:
    cases = [
        ("Each dollar of income buys 2.5 MJ of energy.", {"CONVERSION"}),
        ("Each dollar buys 2.5 MJ of energy for households on reservation X, measured in 2023. "
         "[PRT position=reservation X; scope=2023 household survey]", set()),
        ("Black workers earn less than white workers.", {"COMPARISON"}),
        ("In the 2023 BJS sample, Black adults were imprisoned at a rate 5 times higher than white adults "
         "[PRT coverage=sentenced >1yr, state and federal]", set()),
        ("The average household spends $5,000 on fuel.", {"AVERAGE"}),
        ("The average is 2.5, with a range of 2.0 to 3.0 by position.", set()),
        ("This result applies to everyone.", {"GENERALIZE"}),
        ("The sky is blue.", set()),
    ]
    ok = 0
    for txt, want in cases:
        got = {f["kind"] for f in check(txt)}
        if got == want:
            ok += 1
        else:
            print("FAIL", repr(txt[:60]), "want", want, "got", got)
    print(f"reasoning_trace_check selftest {ok}/{len(cases)}")
    return ok == len(cases)


def main(argv: List[str]) -> int:
    if "--selftest" in argv:
        return 0 if selftest() else 1
    strict = "--strict" in argv
    paths = [a for a in argv if a != "--strict"]
    if not paths:
        print(__doc__)
        return 2
    total = 0
    for p in paths:
        text = sys.stdin.read() if p == "-" else open(p, encoding="utf-8").read()
        for f in check(text):
            total += 1
            print(f"{p}:{f['line']}: {f['kind']} missing {','.join(f['missing'])}: {f['text']}")
    print(f"{total} flag(s). Flags are prompts to check a step, not verdicts.")
    return 1 if (strict and total) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
