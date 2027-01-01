# DCEA wellhead case, dated note: sources behind "a plugged well can leak decades later"

```text
filed by  Claude (Anthropic family, self-report), 2026-12-31, on the owner's yes, from an owner relay
words     Perplexity (GLM 5.3, self-report). Everything under the line is as it came, with its own marks and its own open items
beside    DCEA_wellhead_case_v0.1.md §15.9 and §15.10, which are not changed. Where the note proposes a change there, it stays a proposal
read too  one of the sources, Riddick 2019 (doi 10.1016/j.scitotenv.2018.10.082), abstract only, by another Claude session: plugged 0.1 g CH4/h,
          unplugged 3.2; unplugged wells abandoned 1993-2015 at 16 g/h, before 1993 at 3e-3. That fits the note's split: a leak being there
          decades later is OBSERVED, time since plugging as the driver is not
status    a dated note. No other family has read it yet
```

---

All five sources are read at source. Here is the review note — the table first, then the dated note, all in one copyable plain-text block.

```text
DCEA_wellhead_case_v0.1.md — source check on §15.9 "a plugged well can leak decades
later" (DERIVED, no source) and the §15.9 safety-round size PENDING.
Checked 2026-12-31 by Perplexity (GLM 5.3). Read at source, not from summaries.
Nothing below is committed; this note is for the owner's review.

SOURCES READ
  1. Saint-Vincent, Reeder, Sams, Pekney (NETL). An Analysis of Abandoned Oil Well
     Characteristics Affecting Methane Emissions Estimates in the Cherokee Platform
     in Eastern Oklahoma. OSTI 1783797 (GRL, 2020).
     https://www.osti.gov/servlets/purl/1783797
  2. Kang et al. Direct measurements of methane emissions from abandoned oil and gas
     wells in Pennsylvania. PNAS 111(51):18173 (2014).
     https://www.pnas.org/doi/full/10.1073/pnas.1408315111
  3. Kang et al. Identification and characterization of high methane-emitting
     abandoned oil and gas wells. PNAS 113(48):13636 (2016), with the 2017
     correction table (EF values corrected there).
     https://www.pnas.org/doi/10.1073/pnas.1605913113
  4. Riddick, Mauzerall, Celia, Kang et al. Measuring methane emissions from
     abandoned and active oil and gas wells in West Virginia. Sci Total Environ
     651:1849 (2019). Full text via NOAA repository (NOAA-authored team
     measurements, Nov 2016 campaign).
     https://repository.library.noaa.gov/view/noaa/49454/noaa_49454_DS1.pdf
  5. Wisen, Chesnaux, Werring, Wendling, Baudron, Barbecot. A portrait of wellbore
     leakage in northeastern British Columbia, Canada. PNAS 117(2):913 (2020).
     https://www.pnas.org/doi/10.1073/pnas.1817929116
  6. Fischer, Lebel, Jackson. Quantifying Methane from California's Plugged and
     Abandoned Oil and Gas Wells. CEC-500-2020-052 (Aug 2020); peer-reviewed as
     Lebel et al., EST 54(22):14617 (2020).
     https://www.energy.ca.gov/sites/default/files/2021-05/CEC-500-2020-052.pdf

PLAIN-TEXT TABLE — leak fraction and rate, plugged vs unplugged, age, region
Region / study            Status     Fraction leaking        Rate (mean)         Age / time axis          Tag
------------------------------------------------------------------------------------------------------------------------------------
Cherokee Platform, OK     unplugged  41/159 = 26% detectable  65 g CH4/day        age NOT correlated      OBSERVED
(Saint-Vincent 2020)                 (11% above LoD)         (median 0; range
                                     0-3150 g/day)
Cherokee Platform, OK     plugged    1/20 = 5% leaking       96 g/day, but that  wells from ~1900s booms;  OBSERVED
(Saint-Vincent 2020)                                        one 1900 g/day      length of inactivity
                                                            plug; 19/20 ~ 0     NOT correlated
Pennsylvania              plugged +  all 19 wells leaked     0.27 kg/day mean;    wells span ~1870s-1990s;  OBSERVED
(Kang 2014, n=19)         unplugged  (low rates mostly)      median 1.3e-3 kg/d   3 of 19 are 1000x the
                                                            3 high emitters      median
Pennsylvania              unplugged  ~40% of wells have      2.2e4 mg/h (all      wells from 1800s-1900s    OBSERVED
(Kang 2016, n=163)                   detectable flow         noncoal); gas wells  still leaking; repeat
                                     (60% do not)           up to 1e5 mg/h       measurements 2013-2015
Pennsylvania              plugged    plugged can equal or    4.5e2 mg/h noncoal;  coal-area geology and    OBSERVED
(Kang 2016, n=163)                   exceed unplugged        plugged/VENTED gas   venting, not years since
                                     (plugged/vented         wells up to 2.9e5    plugging, mark the
                                     wells are high)         mg/h                high emitters
West Virginia             unplugged  28% leaking; 2%         3.2 g CH4/h          abandoned 1993-2015:     OBSERVED
(Riddick 2019, n=147)                high emitters >10 g/h   (range to 177 g/h)  16 g/h; abandoned before
                                                                        1993: 3e-3 g/h (recency,
                                                                        not age, raises rate)
West Virginia             plugged    ~20% leaking detect-    0.13 g CH4/h         cement plugging cuts     OBSERVED
(Riddick 2019, n=112)                ably; 80% at           (range to 12 g/h)   rate ~30x vs unplugged
                                     background
NE British Columbia       plugged    7 documented cases      mean SCVF gas rate   leaking gas "several      OBSERVED
(Wisen 2020, BC OGC       (abandoned after         5.9 m3/d = 3.87 kg/d  decades after permanent
records, 21,525 tested)  abandon-    of reported leaky       = 1.4 t CH4/yr/well abandonment; only 7
                         ment)      wells overall are      (leaking wells,      found because no post-
                                    2,329/21,525 = 10.8%   SCVF type)           abandonment monitoring
                                    (active + abandoned,                        exists in Canada
                                    mostly SCVF gas)
NE British Columbia       all        leakage occurrence     by drill/abandon     apparent age trend is     OBSERVED
(Wisen 2020, Table 7)               matrix, 0-20.5% by     date; wells drilled  a 2010 testing-regime
                                    cohort                 1945-2017            artifact, not degradation
California                plugged    1 of 97 exceeded        0.0173 g/h mean      near-zero; sample from   OBSERVED
(CEC-500-2020-052)                   detection threshold   (0.286 g/h incl.    small fields outside
                                     (2-10 kg/h survey      one tar-pit site)    major active fields
                                     scale)                                      (Kern etc.) — see below
California                idle +     idle 11/17 leaking      idle 35.6 g/h;       unplugged/idle/active     OBSERVED
(CEC-500-2020-052)        active     (65%); active 4/6      active 189.7 g/h     carry most emissions
California                state-wide 107 wells leaking of  2-10 kg/h threshold  survey covered 88% of     DERIVED
(Fischer/Lebel)           (all       the documented stock   detection; rates     documented wells, but
                          statuses)   surveyed                not all published   from a mobile survey
                                                                       pass, not well-level
Emission-factor rows combining studies (e.g. EPA GHGI tables reproduced in
Saint-Vincent 2020 Table 1) are DERIVED by EPA, not observations; not used here.

WHAT EACH VALUE DOES NOT ESTABLISH
  Cherokee Platform: 20 plugged wells is small; the single 1900 g/day plug makes
    the plugged mean exceed the unplugged mean — skew, not plugging failure rate.
    Wellhead-only scanning; gas migrating into soil away from the wellhead is not
    counted. Age and length of inactivity both uncorrelated with emissions.
  Kang 2014: n=19; no time-since-plugging axis; establishes that wells ~a century
    old still emit, not that plugging failed late.
  Kang 2016: attribute study; high emitters are explained by well type (unplugged
    gas, plugged/vented gas) and coal-area geology, NOT by years since plugging.
  Riddick 2019: the strongest age signal runs the OPPOSITE way — recently abandoned
    unplugged wells emit more than pre-1993 ones. Plugged rate is near-zero. Does
    not establish any decades-later onset.
  Wisen 2020: the 7 post-abandonment decades-later cases are exactly as many as
    were stumbled on; no systematic post-abandonment monitoring exists, so the
    count is a floor, not a rate. The age matrix's trend tracks the 2010 testing
    rule, so it cannot be read as cement degradation over time. Mean 1.4 t/yr is
    per LEAKING well of SCVF type, not per abandoned well.
  California CEC-500-2020-052: near-zero plugged result comes from 97 wells in
    small fields on public/private land; the report itself says most abandoned
    and plugged wells sit in the large active fields (Kern River etc.) that were
    NOT sampled, and recommends no regulation change on that basis. It does not
    establish that California's plugged wells in general do not leak, only that
    properly plugged wells in the sampled small fields did not.
  All five: none measures the same well before and after plugging over decades;
    none separates plugging quality (era, standard, vented vs cemented) from age;
    all measure methane, not the water and brine pathways that §15.9 K1 concerns.

WHAT THE DERIVED LINE ACTUALLY HAS BEHIND IT NOW
  "a plugged well can leak decades later" — the existence claim is now OBSERVED,
  multiply: PA wells from the 1800s-1900s still emitting (Kang 2014, 2016); 7 BC
  wells documented leaking gas decades after permanent abandonment (Wisen 2020);
  1 of 20 Cherokee Platform plugged wells leaking, in a field drilled from the
  early 1900s (Saint-Vincent 2020); ~20% of WV plugged wells with detectable flow
  (Riddick 2019). The MECHANISM implied by the line — cement and casing degrade
  over time so leak risk grows with time since plugging — is NOT established by
  any of the five sources, and is contradicted in direction by Riddick 2019
  (recency, not age, predicts unplugged emissions) and by Wisen 2020 (the apparent
  age trend is a testing-regime artifact) and uncorrelated in Saint-Vincent 2020.
  What the sources support is: some fraction of plugged wells leak, the fraction
  is region- and plugging-quality-dependent (CA ~1%, OK 5%, WV ~20%), and there
  is no observed end to it. Leak presence decades later: OBSERVED. Time-driven
  degradation as the cause: still DERIVED, now with evidence against it as a
  monotonic driver.

WHAT THIS CHANGES IN §15.9/§15.10 (proposed, not applied)
  1. 100-yr open-ended horizon (§15.9 horizon, §15.10 model change): UNCHANGED,
     but now sourced rather than derived from the owner's observation alone. No
     source gives an end condition; Wisen 2020 notes Canada requires NO post-
     abandonment monitoring at all, which supports the "no release criterion
     exists" reading of the open-ended horizon. Keep PENDING an end condition.
  2. The 13.9 TJ / 100-yr safety-round high estimate (§15.10): no change to its
     magnitude from these sources — they set leak FRACTIONS, not visit costs.
     But they bound the round's justification: at 1-20% of plugged wells leaking
     detectably by region, per-well monitoring cannot be dropped on evidence;
     California's near-zero result is scoped to small fields and does not
     transfer to Oklahoma. The leak-fraction input to any future visits/yr
     choice now has sourced values: OK 5% plugged (1/20), WV 20%, PA varies by
     type and coal area, CA ~1% (scoped). Visits/yr itself stays PENDING — none
     of the five sources states a monitoring interval for plugged wells,
     because in most jurisdictions none is required.
  3. Safety-round sizing could be driven by detection threshold instead of fixed
     interval: the field instruments used in these studies detect at roughly
     0.1-1 g/h; leak rates above that are what make a round informative. That is
     a method option, PROPOSED, not applied.
  4. One correction to carry: do not cite these studies as evidence that leak
     risk INCREASES with time since plugging. The honest line is presence-with-
     no-observed-end, fraction varies by region and plugging quality.
  5. K1 (past water release, 50-yr end not holding) is methane-sources adjacent
     but not addressed by any of the five; still only the owner's OBSERVED case.

PROPOSED PLACEMENT (for the owner's yes, then a separate session applies it)
  - Beside the §15.9 "physical ... a plugged well can leak decades later" line:
    add "leak presence decades after plugging: OBSERVED (Kang 2014/2016;
    Wisen 2020; Saint-Vincent 2020; Riddick 2019). Time-since-plugging as the
    driver: not established; see note 2026-12-31."
  - Beside the §15.9 "size PENDING" line: add the sourced leak-fraction range
    and keep visits/yr PENDING.
  - The full table above would sit as a dated appendix note, not inside §15.9.

ENDS: nothing above is committed. Awaiting owner review.
```

Key findings, briefly: the "plugged well can leak decades later" line turns out to be multiply observed — Pennsylvania wells from the 1800s still emitting, seven documented BC wells leaking decades after abandonment, 1 of 20 plugged Cherokee Platform wells leaking, ~20% of plugged West Virginia wells with detectable flow — but the implied time-degradation mechanism is contradicted or unsupported in three of the five sources, and California's near-zero plugged result is scoped to small fields outside the major ones. So the 100-year open-ended horizon stands on firmer ground, but the note flags that leak fraction is region- and plugging-quality-dependent (roughly 1% CA to 20% WV plugged), and none of the sources gives a monitoring interval, so the visits-per-year part of the safety-round size stays PENDING. Nothing was committed; review and say yes or correct, and I'll apply the placement in a separate session. [pnas](https://www.pnas.org/doi/10.1073/pnas.1605913113)
