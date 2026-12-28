# Read-depth audit: results (2026-11-29)

Co-authored. CC0. This file reports the audit pre-registered in `PREREGISTRATION.md`, committed at 4a0fc11 (2026-11-30T01:45:33Z UTC) before any re-read. Per-claim judgments, verbatim quotes and locators are in `results.json`. The pre-registration is not edited.

## What was done

All 55 claims were re-read against the full source text. 50 quotes are exact strings in the downloaded text, 2 are table cells, and 3 are repository lines read with `git show` at the pinned commit. Each judgment can be checked by searching the source for its `quote`.

## Results by depth at entry

Change rate = CHANGED / (CONFIRMED + CHANGED). NOT_FOUND and UNREADABLE were 0 at every depth.

| Depth at entry | All: n | All: changed | All: rate (Wilson 95%) | Blind: n | Blind: changed | Blind: rate (Wilson 95%) |
|---|---|---|---|---|---|---|
| SNIPPET | 5 | 1 (C32) | 20% (3.6–62.4%) | 4 | 0 | 0% (0–49.0%) |
| SNIPPET_OR_ABSTRACT | 27 | 4 (C06, C07, C19, C14) | 14.8% (5.9–32.5%) | 23 | 1 (C14) | 4.3% (0.8–21.0%) |
| EXTRACTED | 20 | 0 | 0% (0–16.1%) | 20 | 0 | 0% (0–16.1%) |
| UNRECORDED | 3 | 0 | 0% (0–56.2%) | 3 | 0 | 0% (0–56.2%) |
| Total | 55 | 5 | 9.1% | 50 | 1 | 2.0% |

The blind subset excludes the 5 pilot claims, which had already been judged in a non-blind pass.

## The changed claims

| ID | Blind | Subtype | Entered as | Verbatim source says |
|---|---|---|---|---|
| C14 | yes | SCOPE | Judge-assignment design finds no significant racial difference in the earnings effect | The comparison is Black vs **non-Black** defendants: "Non-black defendants show somewhat larger cumulative losses ... differences are not statistically significant" ([PMC12382332](https://pmc.ncbi.nlm.nih.gov/articles/PMC12382332/)). It is not a Black-vs-white comparison. |
| C06 | pilot | PLACE | Milwaukee | "We replicate the design of the Milwaukee study in New York City" ([Pager, Western & Sugie](https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/)) |
| C07 | pilot | DESIGN | Race varied, record held fixed | "The first team paired two white applicants ... The second team paired two similar black applicants" |
| C19 | pilot | SCOPE | n > 40 million children | The abstract does say "more than 40 million children", but that is the full data. The 7.5% statistic uses "the 9,867,736 children in the core sample (1980-82 birth cohorts)" ([Chetty et al. 2014](https://www.nber.org/system/files/working_papers/w19843/w19843.pdf)). The number was attached to the wrong statistic. |
| C32 | pilot | SCOPE | Tax-record mobility studies miss people who don't file | Information returns "give us information on the earnings of those who do not file tax returns". The gap is narrower: years before 1999 and people with no information return. |

## Pilot reversal: C27

The pilot marked C27 ("instrument: audited corporate tax disclosures") as CHANGED, and PRT v0.1 recorded a dated correction to "10-K disclosures + Senate lobbying filings". The verbatim abstract reads "we use audited corporate tax disclosures" ([Alexander, Scholz & Mazza](http://www.kropfpolisci.com/rates.of.return.for.corps.from.lobbying.pdf)). The original wording was the authors' own. The pilot correction was made at EXTRACTED depth, and it was an overcorrection. C27 is CONFIRMED.

This means that 1 of the 5 pilot corrections was itself wrong. Corrections are claims too, and they have a read depth.

## Decision rule applied (as registered)

| Depth | Blind evidence | Rule outcome | In code |
|---|---|---|---|
| SNIPPET_OR_ABSTRACT | 1 CHANGED (C14) | **Cap at DERIVED** | `READ_DEPTH_CAPPED = ("SNIPPET", "ABSTRACT")`, flag `READ_DEPTH_CAP:<depth>` |
| SNIPPET (pure) | 0/4 CHANGED, 0 NOT_FOUND | Flag only, by the letter of the rule | Capped anyway; see judgment call J1 |
| EXTRACTED | 0/20 CHANGED, 0 NOT_FOUND | Flag only | `READ_DEPTH_BELOW_VERBATIM:EXTRACTED` |
| UNRECORDED | 0/3 CHANGED, 0 NOT_FOUND | Flag only | `READ_DEPTH_BELOW_VERBATIM:UNRECORDED` (the default) |
| VERBATIM | — | Needs quote and locator | Without a quote: `VERBATIM_WITHOUT_QUOTE`, then treated as UNRECORDED |
| CONSTRUCTED | — | Exempt | No flag |

### Judgment calls not fixed by the pre-registration

- **J1. SNIPPET is capped, though its own blind bucket is 0/4.** The new field separates SNIPPET from ABSTRACT, but the evidence does not: 27 of the 32 shallow claims were entered as the mixed SNIPPET_OR_ABSTRACT, and that bucket triggers the cap. The rule does not say how a mixed bucket maps onto the split levels. I applied the cap to both. With n = 4, the pure SNIPPET interval (0–49%) cannot support a flag-only outcome either. This is open to contest. A re-audit that records SNIPPET and ABSTRACT separately would settle it.
- **J2. Flag-only for EXTRACTED rests on 20 claims (upper bound 16.1%).** The C27 reversal shows that an EXTRACTED-depth *correction* went wrong. That was a pilot event, so the rule does not count it. It is recorded here because it bears on the same question.

## Deviations from the method

- **D1.** The AJCA text (SSRN 1375082 copy) and the UNECE WP7 text were obtained through the fetch tool with no extraction prompt, which returns cleaned page text. Direct download of the AJCA PDF hit a bot check. The UNECE text was not saved to a file, so the C28, C29 and C31 quotes cannot be rechecked from a saved copy here. They can be rechecked against the [UNECE PDF](https://unece.org/sites/default/files/2022-09/WP7_USA_Velkoff_ENG.pdf).
- **D2.** The Census PES report PDF returned empty text through `pdftotext`. Per the fallback order, the official [Census press release](https://www.census.gov/newsroom/press-releases/2022/2020-census-estimates-of-undercount-and-overcount.html) (C30) and the UNECE paper by the Census Bureau's Velkoff (C28, C29, C31) were used. The group-quarters exclusion (C31) also appears in the [Texas Demographic Center slides](https://demographics.texas.gov/Resources/TDC/Conference/873b9156-f680-4fdf-bd5a-828252d98dde/20220525_2020CensusCoverageResultsFrom.pdf).
- **D3.** The Richmond Fed paper was read from the Richmond Fed's own PDF rather than the FRASER landing page.
- **D4.** C48 is CONFIRMED on its parts (306,254 NC + 158,665 Ohio cases). The total, 464,919, is our sum and is not stated in the paper.

## Extra findings (outside the registered claims)

These were seen during the re-read. They are not part of the rate.

- **E1. Author order (AJCA).** The paper lists Alexander, Scholz, Mazza. The PGL and PRT docs say "Alexander, Mazza & Scholz". This is an ATTRIBUTION error, noted beside each occurrence.
- **E2. AJCA internal inconsistency.** The introduction says "Our study identifies 496 firms reporting repatriating ... Of these, 476 provide information". The methods section gives 1,350 mentioning, 476 repatriating, and amounts for 450. The counts are not reconciled in the source, and we do not reconcile them.
- **E3. BJS race estimates rest on older survey ratios.** The 2023 counts by race use ratio adjustments computed "once using the 2004 SISCF and once using the 2016 SPI". The 1,218 and 231 per 100,000 rates are therefore 2023 totals split by 2004 and 2016 ratios. That is a time hop inside the source.
- **E4. Judge-assignment sample restriction.** The sample includes only defendants "ever observed in the Social Security "Data Master-1" Database" (inner quote marks normalized from the source). Anyone not in that file is outside the denominator.
- **E5. Brennan race breakdown.** Brennan reports race splits for the formerly imprisoned only. For felony conviction without prison, "BJS does not track the racial breakdown of people entering or exiting probation".

## What this does not establish

- The rate applies to this session's entries by this reader. It is not a general rate for shallow reading.
- The reader is not independent: Perplexity entered the claims and judged them. Every judgment carries its quote so that Claude, Kimi or the user can overturn it.
- CONFIRMED means a verbatim passage states the claim. It does not mean the source's own measurement is right; that is DRT's and PGL's job.
