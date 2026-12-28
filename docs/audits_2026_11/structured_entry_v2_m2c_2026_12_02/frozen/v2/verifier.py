#!/usr/bin/env python3
"""Layout-tolerant quote verifier (structured-entry v2, DRAFT). Co-authored. CC0. Stdlib only.

v1 checked a quote as one string (substring, or 80% of 5-word shingles). It rejected real
quotes from tables, slides and two-column PDFs, and multi-part quotes ("A" and "B").

v2 rules:
  1. Normalize both texts: case, unicode quotes/dashes, markdown, table pipes, bullets,
     hyphenation at line breaks, thousands separators in numbers (249,639 -> 249639).
  2. Split a quote into parts at quote-mark pairs, ellipses, bullets, and " / ".
  3. A part of 1 token is UNCHECKABLE (ignored). A part of 2+ tokens must verify.
  4. A part VERIFIES if its tokens occur in the source
       (a) contiguously (EXACT), or
       (b) for parts of 6+ tokens only, as consecutive RUNS of the part, in order, each
           run at least 3 tokens long (the last run at least 2), with other source text
           allowed between runs, all within 3 x len(part) + 40 source tokens (IN_RUNS).
           This tolerates column interleaving, slide cells and footnote markers, while a
           single swapped or inserted word breaks a run.
     Parts of 2-5 tokens must be EXACT. No token may be missing, added or reordered.
     Tokens keep letters and digits together ("w2" is one token), so numbers and labels
     must match exactly.
  (dev-set revision 2026-11-30: v0 used an unconstrained in-order match over the span
   and split "w2" into "w" + "2"; the dev set showed both accept altered quotes.)
  5. A field VERIFIES if it has at least one checkable part and every checkable part
     verifies.

What it does not do: it does not check that the quote supports the field's value. It
checks only that the quoted words are the source's words.
"""
import re
import sys

_REPL = (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u201e", '"'),
         ("\u2014", " - "), ("\u2013", "-"), ("\u2212", "-"), ("\u00a0", " "), ("\ufb01", "fi"),
         ("\ufb02", "fl"))
ELLIPSIS = re.compile(r"\u2026|\.\s?\.\s?\.|\[\s?\.\.\.\s?\]")


def normalize(s):
    for a, b in _REPL:
        s = s.replace(a, b)
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)       # hyphenation across a line break
    s = s.lower()
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)           # 249,639 -> 249639
    return s


def tokens(s):
    return re.findall(r"\d+\.\d+(?![a-z0-9])|[a-z0-9]+(?:'[a-z]+)?", normalize(s))


def split_parts(quote):
    q = normalize(quote)
    q = re.sub(r"^[\s>\-\*\u2022]+", "", q, flags=re.M)
    quoted = re.findall(r'"([^"]{3,})"', q)
    base = quoted if quoted else [q]
    parts = []
    for b in base:
        for p in re.split(ELLIPSIS.pattern + r"|\n\s*[\-\*\u2022]\s+| / ", b):
            if p and p.strip():
                parts.append(p.strip())
    return parts


class Source:
    def __init__(self, text):
        self.tok = tokens(text)
        self.pos = {}
        for i, t in enumerate(self.tok):
            self.pos.setdefault(t, []).append(i)

    def find(self, part_tokens):
        """Return 'EXACT', 'IN_RUNS' or None."""
        if not part_tokens:
            return None
        n = len(part_tokens)
        starts = self.pos.get(part_tokens[0], [])
        for s in starts:
            if self.tok[s:s + n] == part_tokens:
                return "EXACT"
        if n < 6:
            return None
        span = 3 * n + 40
        for s in starts:
            if self._runs(part_tokens, s, s + span):
                return "IN_RUNS"
        return None

    def _runs(self, q, start, limit):
        """Match q as consecutive runs; each run >= 3 tokens (last >= 2); runs start at or after the previous end."""
        qi, j, first = 0, start, True
        while qi < len(q):
            best_len, best_j = 0, None
            cands = [start] if first else [k for k in self.pos.get(q[qi], []) if j <= k < limit]
            for k in cands:
                L = 0
                while qi + L < len(q) and k + L < len(self.tok) and self.tok[k + L] == q[qi + L]:
                    L += 1
                if L > best_len:
                    best_len, best_j = L, k
            remaining = len(q) - qi
            need = 2 if best_len == remaining else 3
            if best_len < need:
                return False
            qi += best_len
            j = best_j + best_len
            first = False
        return j <= limit


def verify(quote, source):
    """Return dict(verified, parts=[(part, n_tokens, result)])."""
    if not quote or normalize(quote).strip(" .\"'").startswith("not stated"):
        return {"verified": False, "parts": [], "reason": "NO_QUOTE"}
    out, checkable = [], 0
    for p in split_parts(quote):
        pt = tokens(p)
        if len(pt) < 2:
            out.append((p, len(pt), "UNCHECKABLE"))
            continue
        checkable += 1
        out.append((p, len(pt), source.find(pt) or "NOT_FOUND"))
    if checkable == 0:
        return {"verified": False, "parts": out, "reason": "NO_CHECKABLE_PART"}
    ok = all(r in ("EXACT", "IN_RUNS", "UNCHECKABLE") for _, _, r in out)
    return {"verified": ok, "parts": out, "reason": None if ok else "PART_NOT_FOUND"}


def selftest():
    two_col = ("In 2023, black adults (1,218 per 100,000) were was 460 sentenced prisoners per "
               "100,000 adult U.S. imprisoned with a sentence of more than 1 year at residents")
    S = Source(two_col + " Race Black (N=249639) 11.90 247.36 This measure gives an overall "
               "return of 220 times the investment.")
    cases = [
        ("exact", verify('"black adults (1,218 per 100,000)"', S)["verified"]),
        ("thousands separator", verify("per 100000", S)["verified"]),
        ("two-column interleave, runs >= 3", verify(
            "in 2023 black adults 1218 per 100000 were imprisoned with a sentence of more than 1 year", S)["verified"]),
        ("KNOWN COST: interleave leaving a 1-2 word run is rejected", not verify(
            "black adults were imprisoned with a sentence of more than 1 year", S)["verified"]),
        ("table pipes", verify("Black (N=249639)|11.90|247.36", S)["verified"]),
        ("multi-part both real", verify('"black adults" and "overall return of 220 times"', S)["verified"]),
        ("multi-part one fake", not verify('"black adults" and "overall loss of 220 times"', S)["verified"]),
        ("reworded rejected", not verify("Using this measure, there was an overall return of 220 times the investment.", S)["verified"]),
        ("number altered rejected", not verify("black adults (1,219 per 100,000)", S)["verified"]),
        ("group swapped rejected", not verify("white adults (1,218 per 100,000)", S)["verified"]),
        ("reordered rejected", not verify("100,000 per 1,218 adults black", S)["verified"]),
        ("single token uncheckable", verify('"Black"', S)["reason"] == "NO_CHECKABLE_PART"),
        ("not stated", verify("NOT STATED", S)["reason"] == "NO_QUOTE"),
        ("ellipsis split", verify("black adults ... overall return of 220 times", S)["verified"]),
        ("label with digit", not verify("Race Black (N=249639) 11.90 247.36 w3", S)["verified"]
         and tokens("W2 earnings") == ["w2", "earnings"]),
        ("swap matched to later word rejected", not verify(
            "imprisoned with a sentence of more than 1 year at black adults", S)["verified"]),
        ("decimal not glued to a word", tokens("sections.1 we") == ["sections", "1", "we"]
         and tokens("1.2% of") == ["1.2", "of"]),
        ("short part must be exact", not verify('"black were"', S)["verified"]),
    ]
    bad = [n for n, ok in cases if not ok]
    print("verifier selftest %d/%d" % (len(cases) - len(bad), len(cases)))
    for n in bad:
        print("  FAIL", n)
    return not bad


if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
