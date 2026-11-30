#!/usr/bin/env python3
"""Build items.json for structured-entry v2 from candidates.json plus hand decisions. Stdlib only.

ACCEPT: candidate order -> measurand (written by hand, before any reader output).
REJECT: candidate order -> reason code, for every candidate before the last accepted one.
  R1 not running text (garbled extraction, column interleave, caption, header, math)
  R2 the selected value is a citation, page, volume, footnote marker or document label
  R3 duplicate sentence text of an earlier candidate
  R4 source already has 4 accepted items
  R5 fragment: the split cut the sentence so its subject or object is missing
Checks: a measurand may not contain the item's key_value or any of its key_scope alternatives.
ERROR stratum: the 6 v1 ERROR items, copied unchanged from ../structured_entry/items.json.
"""
import json
import re

ACCEPT = {
    2: "how the nonemployment rate of high school graduates changes with age",
    3: "the rearrest rate after release from prison",
    4: "the age limit for persons held in privately operated facilities who are included in the custody counts",
    5: "the range of college attendance rates across areas, from the bottom to the top decile",
    7: "the share of the lifetime earnings gap explained by incarceration and nonemployment, for high school graduates",
    8: "the coverage error the post-enumeration survey found for people aged 50 and over",
    9: "how estimates by race or ethnicity are rounded",
    10: "the year-over-year change in imprisonment rates by race",
    11: "median family wealth by race",
    12: "the size threshold for a facility to be classified as large in the survey",
    14: "the correlation in cost of living between where a child lives at age 30 and where the child grew up",
    17: "how many jurisdictions the recidivism and incarceration comparison (panel B of figure B.2) covers",
    18: "the commute-time cutoff used to define short commutes",
    19: "the mean age at the first point where income is measured",
    20: "the share of the core sample affected by the upper-tail income adjustments",
    21: "the lifetime earnings loss from first-time incarceration, for people with less than a high school diploma",
    22: "the number of entities reporting repatriation amounts",
    32: "the total amount of repatriations analyzed",
    36: "the share of each birth cohort linked through dependent claiming",
    37: "the average-daily-population threshold of the largest jurisdiction size group in the detention-length comparison",
    42: "the divisor applied to days incarcerated in the 'pred using pre-covariates' measure",
    48: "monthly take-home pay in the month before arrest",
    58: "the hourly wage at the 40th percentile in the no-contact baseline group",
    62: "the additional years of confinement implied by a negative earnings shock, for high school dropouts with a criminal record",
    63: "the number of admissions processed in the 12 months ending June 30",
    64: "the repatriation threshold for inclusion in the appendix I descriptive statistics",
    67: "the total estimated tax savings from repatriation",
    68: "the gap in college attendance rates between the lowest- and highest-income families",
    72: "the share claiming earned income tax credits",
    78: "the probability of moving from the bottom fifth to the top fifth of the income distribution",
}
REJECT = {0: "R5", 1: "R1", 6: "R1", 13: "R1", 15: "R2", 16: "R2", 23: "R4", 24: "R1", 25: "R4",
          26: "R4", 27: "R5", 28: "R1", 29: "R1", 30: "R1", 31: "R2", 33: "R4", 34: "R1", 35: "R1",
          38: "R1", 39: "R4", 40: "R4", 41: "R4", 43: "R4", 44: "R4", 45: "R1", 46: "R3", 47: "R2",
          49: "R4", 50: "R3", 51: "R1", 52: "R1", 53: "R4", 54: "R1", 55: "R2", 56: "R1", 57: "R1",
          59: "R1", 60: "R2", 61: "R1", 65: "R4", 66: "R2", 69: "R1", 70: "R5", 71: "R4", 73: "R4",
          74: "R1", 75: "R4", 76: "R4", 77: "R4"}


def main():
    c = json.load(open("candidates.json"))
    cands = c["candidates"]
    last = max(ACCEPT)
    assert set(ACCEPT) | set(REJECT) == set(range(last + 1)), "every candidate up to the last accepted needs a decision"
    assert not set(ACCEPT) & set(REJECT)
    items, per = [], {}
    for o in sorted(ACCEPT):
        x = cands[o]
        m = ACCEPT[o].lower()
        assert not re.search(r"(?<![\d.])" + re.escape(x["key_value"][0]) + r"(?![\d])", m), (o, "value in measurand")
        for g in x["key_scope"]:
            for a in g:
                assert not re.search(r"(?<![a-z\-])" + re.escape(a), m), (o, "scope word in measurand", a)
        per[x["source_key"]] = per.get(x["source_key"], 0) + 1
        assert per[x["source_key"]] <= 4
        items.append(dict(id="N%02d" % (len(items) + 1), stratum="MAIN", order=o, source_key=x["source_key"],
                          url=x["url"], measurand=ACCEPT[o], sentence=x["sentence"], key_value=x["key_value"],
                          key_scope=x["key_scope"], key_wrong=x["key_wrong"]))
    assert len(items) == 30
    v1 = json.load(open("../structured_entry/items.json"))["items"]
    for it in v1:
        if it["role"] == "ERROR":
            items.append(dict(id=it["id"], stratum="ERROR_V1", source_key=it["source_key"], url=it["url"],
                              measurand=it["measurand"], key_value=[], key_scope=it["key_require"],
                              key_wrong=it["key_wrong"]))
    json.dump(dict(registered="2026-11-30", candidate_seed=c["seed"], n_candidates=c["n"],
                   rejections={str(k): v for k, v in sorted(REJECT.items())}, items=items),
              open("items.json", "w"), indent=1, ensure_ascii=False)
    print("items:", len(items), "per source:", per)


if __name__ == "__main__":
    main()
