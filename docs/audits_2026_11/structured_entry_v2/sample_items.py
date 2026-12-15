#!/usr/bin/env python3
"""Draw candidate items for structured-entry v2 (pre-registered; see PREREGISTRATION.md). Stdlib only.

Mechanical steps:
  1. Pool: saved source texts with a public URL (SOURCES). Repository files (nd, ma, sa),
     the empty pes_report and the bot-check UNECE page are excluded.
  2. Sentences: normalized text (verifier.normalize), whitespace collapsed, split after
     ". ", "? ", "! " or "; ". Keep sentences of 12-60 words.
  3. A sentence is a candidate if it has
       - a VALUE: a number that is not a bare year (1900-2039), not a single digit, not an
         ordinal or label ("25th", "w2"), not the first token (footnote marker);
       - at least one SCOPE token from LEXICON (whole words);
       - at most 8 numbers (excludes table rows), and none of REF_MARKS (excludes references);
       - no 8-word overlap with any read-depth audit quote (../read_depth/results.json),
         so no item repeats a claim already audited.
  4. Order: random.Random(SEED).shuffle of all candidates (sorted first, for determinism).
  5. Acceptance (by hand, in that order, reason recorded for each rejection, see items.json):
       reject if the sentence is garbled by extraction, if its only values are
       citation/page/section/table numbers, or if the source has the same number with
       the same scope words in an earlier accepted item. Stop at N accepted, max 4 per source.
Keys are mechanical from the sentence (make_keys): key_value = the first VALUE with %, $ or a decimal
point, else the first VALUE; key_scope = one group per LEXICON token matched (its listed
alternatives) plus one group for the years, if any; key_wrong = OPPOSITE of any matched
token whose opposite does not occur in the sentence.

Usage: python sample_items.py TEXT_DIR candidates.json
"""
import json
import random
import re
import sys

import verifier as V

SEED = 20261201
SOURCES = {
    "ajca": "http://www.kropfpolisci.com/rates.of.return.for.corps.from.lobbying.pdf",
    "bjs_j": "https://bjs.ojp.gov/document/ji23st.pdf",
    "bjs_p": "https://bjs.ojp.gov/document/p23st.pdf",
    "brennan": "https://www.brennancenter.org/our-work/research-reports/conviction-imprisonment-and-lost-earnings-how-involvement-criminal",
    "chetty_aer": "https://eml.berkeley.edu/~saez/chettyetalAEAPPNBER14.pdf",
    "chetty_qje": "https://www.nber.org/system/files/working_papers/w19843/w19843.pdf",
    "pager": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/",
    "pes": "https://www.census.gov/newsroom/press-releases/2022/2020-census-estimates-of-undercount-and-overcount.html",
    "pes_tx": "https://demographics.texas.gov/Resources/TDC/Conference/873b9156-f680-4fdf-bd5a-828252d98dde/20220525_2020CensusCoverageResultsFrom.pdf",
    "pmc_iv": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12382332/",
    "richmond": "https://www.richmondfed.org/-/media/RichmondFedOrg/publications/research/working_papers/2021/wp21-11.pdf",
    "rsf": "https://www.rsfjournal.org/content/5/1/198",
}
# scope classes; each entry: canonical -> alternatives accepted in an answer (prefix match).
# Synonyms for prisoners, inmates, firms and corporations were added on 2026-11-30 after
# reading the candidate sentences and before any reader output existed.
LEXICON = {
    "race": {"black": ["black", "african american"], "white": ["white"], "hispanic": ["hispanic", "latino"],
             "latino": ["latino", "hispanic"], "asian": ["asian"], "non-black": ["non-black", "nonblack"],
             "non-hispanic": ["non-hispanic"], "american indian": ["american indian", "native american"]},
    "sex": {"men": ["men", "male"], "women": ["women", "female"], "male": ["male", "men"], "female": ["female", "women"]},
    "age": {"children": ["children", "child"], "parents": ["parents", "parent"], "adults": ["adults", "adult"],
            "youth": ["youth"], "juveniles": ["juvenile"]},
    "place": {"united-states-x": ["united states", "u.s.", "national"], "texas": ["texas"],
              "state": ["state"], "federal": ["federal"], "county": ["county", "counties"],
              "commuting zone": ["commuting zone", "cz"], "local": ["local"]},
    "time": {},  # filled per sentence with its years
    "population": {"prisoners": ["prisoner", "inmate", "incarcerated", "imprisoned"], "inmates": ["inmate", "prisoner", "incarcerated"], "defendants": ["defendant"],
                   "applicants": ["applicant"], "firms": ["firm", "compan", "corporation"], "corporations": ["corporation", "compan", "firm"],
                   "households": ["household"], "residents": ["resident"], "workers": ["worker"],
                   "respondents": ["respondent"], "jails": ["jail"], "prisons": ["prison"]},
}
OPPOSITE = {"black": "white", "white": "black", "men": "women", "women": "men", "male": "female",
            "female": "male", "children": "parents", "parents": "children", "state": "federal",
            "federal": "state", "jails": "prisons", "prisons": "jails", "non-black": "white"}
REF_MARKS = ("et al", "doi", "http", "www.", "vol.", "pp.", "journal of", "working paper", "isbn", "retrieved")
YEAR = re.compile(r"^(19\d\d|20[0-3]\d)$")


def sentences(text):
    t = re.sub(r"\s+", " ", V.normalize(text))
    for s in re.split(r"(?<=[.?!;])\s+", t):
        w = s.split()
        if 12 <= len(w) <= 60:
            yield s.strip()


def values(s):
    nums = [m for m in re.finditer(r"(?<![a-z0-9.\-])\$?\d+(?:\.\d+)?%?(?![0-9a-z])", s)]
    out = []
    for m in nums:
        n = m.group(0)
        if m.start() == 0:          # leading footnote marker
            continue
        core = n.strip("$%")
        if YEAR.match(core) or (len(core) == 1 and "%" not in n and "$" not in n):
            continue
        out.append(n)
    return nums, out


def matched(s):
    hits = {}
    s = s.replace("united states", "united-states-x")  # so "state" does not match "united states"
    for cls, d in LEXICON.items():
        for canon in d:
            if re.search(r"(?<![a-z\-])" + re.escape(canon) + r"s?(?![a-z])", s):
                hits.setdefault(cls, []).append(canon)
    years = sorted(set(y for y in re.findall(r"(?<!\d)((?:19|20[0-3])\d)(?!\d)", s)))
    if years:
        hits["time"] = years
    return hits


def make_keys(s):
    nums, vals = values(s)
    hits = matched(s)
    pref = [x for x in vals if "%" in x or "$" in x or "." in x]
    v = (pref or vals)[0]
    core = v.strip("$%")
    key_value = [core]
    scope = []
    for cls, toks in hits.items():
        if cls == "time":
            scope.append(toks)
            continue
        for t in toks:
            scope.append(sorted(set(LEXICON[cls][t])))
    wrong = []
    for cls, toks in hits.items():
        for t in toks:
            o = OPPOSITE.get(t)
            if o and not re.search(r"(?<![a-z\-])" + re.escape(o), s):
                wrong.append(o)
    return dict(key_value=key_value, key_scope=scope, key_wrong=sorted(set(wrong)))


def audited_shingles():
    r = json.load(open("../read_depth/results.json"))["results"]
    sh = set()
    for x in r:
        w = V.tokens(x.get("quote") or "")
        sh |= {" ".join(w[i:i + 8]) for i in range(max(0, len(w) - 7))}
    return sh


def main(text_dir, out_p):
    sh = audited_shingles()
    cands = []
    for k in sorted(SOURCES):
        for s in sentences(open("%s/%s.txt" % (text_dir, k), errors="ignore").read()):
            nums, vals = values(s)
            if not vals or len(nums) > 8 or any(m in s for m in REF_MARKS):
                continue
            hits = matched(s)
            if not any(c != "time" for c in hits):
                continue
            w = V.tokens(s)
            if any(" ".join(w[i:i + 8]) in sh for i in range(max(0, len(w) - 7))):
                continue
            cands.append(dict(source_key=k, url=SOURCES[k], sentence=s, **make_keys(s)))
    cands.sort(key=lambda c: (c["source_key"], c["sentence"]))
    random.Random(SEED).shuffle(cands)
    for i, c in enumerate(cands):
        c["order"] = i
    json.dump(dict(seed=SEED, n=len(cands), candidates=cands), open(out_p, "w"), indent=1, ensure_ascii=False)
    print("candidates:", len(cands))


if __name__ == "__main__":
    main(*sys.argv[1:3])
