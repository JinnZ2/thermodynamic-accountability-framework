# Position-Gradient Money/Energy Ledger (PGL) v0.1

Co-authored. CC0. Status: PROPOSED. Code: `core/position_gradient.py` (stdlib, Python 3.9+, selftest 20/20). Builds on `core/denominator_trace.py` (DRT).

Tags: OBSERVED = field report. DERIVED = literature or calculation. PROPOSED = design choice. CONSTRUCTED = demo value, not a finding.

## 1. Direction (from the user, 2026-11-29)

DCEA R13 converts money to energy at "that date's rate". The user's point is that no single rate exists:

- **It depends on who you are.** How much energy a dollar costs you to earn, and how much it returns, depends on birthplace, the family you were born into, skin color as other people and institutions respond to it, culture, and whether you can hold your economic grade once you reach it. Money is a gradient across people.
- **Loss events strike some positions more often.** If incarceration risk depends partly on skin color, the same effort and money is kept for a shorter time.
- **Birth class changes the return on each dollar.** Higher positions can buy protection (lobbying, legislation) and push energy costs onto others while keeping their dollar. The higher the position, the more of its dollar-for-energy is externalized.

The aim is an equation that is "at least more honest than it is right now": each of these terms is declared, graded, and traced to a measurement or left PENDING.

## 2. Terms (PROPOSED)

For agent \(i\) (a person or household) with declared position \(x_i\). No field of \(x_i\) is assumed causal; causal share is a separate measurement (§4).

| symbol | meaning | unit |
|---|---|---|
| \(a_i\) | energy spent to earn one dollar | MJ/$ |
| \(b_i\) | need-energy obtained per dollar spent, at the prices this agent actually faces | MJ/$ |
| \(\rho_i = b_i/a_i\) | money's energy return for this agent | — |
| \(K_i\) | built-up stock (savings, skill, tenure, property, relationships), held as invested energy | MJ |
| \(\lambda_k(x_i)\), \(\ell_k(x_i)\) | rate of loss event \(k\); fraction of \(K\) it takes | 1/yr; — |
| \(E^{\text{rebuild}}_k\), \(E^{\text{scar}}_k\) | energy to rebuild after an event; lasting cost per year afterward | MJ; MJ/yr |
| \(E^{\text{guard}}_i\) | energy spent lowering one's own risk (vigilance, avoidance, legal costs) | MJ/yr |
| \(T_{i\to j}\) | energy cost pushed from \(i\) onto \(j\); \(j\) may be UNLOCATED | MJ/yr |
| protection | dollars spent by \(i\) to lower its own \(\lambda_k\) by \(\Delta\lambda\); the \(\Delta\lambda\) lands on a named \(j\) or on UNLOCATED | $/yr; 1/yr |

Equations:

\[ \frac{dK_i}{dt} = I_i - \mu K_i - \sum_k \lambda_k^{\text{eff}}(x_i)\,\ell_k(x_i)\,K_i, \qquad \tau_{1/2,i} = \frac{\ln 2}{\mu + \sum_k \lambda_k^{\text{eff}} \ell_k} \]

\[ \dot E^{\text{loss}}_i = \sum_k \lambda_k^{\text{eff}}\big[\ell_k K_i + E^{\text{rebuild}}_k + E^{\text{scar}}_k\big] + E^{\text{guard}}_i \]

\[ \kappa_i^{\text{private}} = b_i, \qquad \kappa_i^{\text{full}} = b_i + \frac{\sum_j T_{i\to j}}{\text{spend}_i}, \qquad X_i = \frac{\kappa^{\text{full}}_i - \kappa^{\text{private}}_i}{\kappa^{\text{full}}_i} \]

- \(\kappa^{\text{private}}\) is the energy a dollar brings to the agent. \(\kappa^{\text{full}}\) adds the energy that dollar commands from others. \(X\) is the externalized share.
- \(\lambda^{\text{eff}}\) is the rate after anyone's protection spending. A hazard lowered for one agent is moved, not deleted. This is DCEA R12 (transfers are charged back), applied to risk.

## 3. Rules (PROPOSED)

1. **Unknown stays unknown.** Any PENDING input gives `None` for every output that depends on it, never 0 (DCEA R11). \(E^{\text{guard}}\) starts PENDING because no instrument for it was found.
2. **Externalized cost is conserved.** Every \(T_{i\to j}\) lands on a named ledger or on UNLOCATED. `conservation()` reports the UNLOCATED share, and that share is a finding in itself: it is cost whose bearer has not been identified.
3. **A single national rate is the claim \(\nabla_x\kappa = 0\).** `gradient_check()` flags it when agents' rates differ, when any agent's rate is PENDING, or when the national rate is PENDING. It passes only on a measured zero gradient.
4. **Each coefficient holds within its measurement root** (DRT). Using a group rate for one person is a transfer, graded PROJECTED, never MEASURED.

## 4. Measurement roots found (2026-11-29; read at search-snippet or abstract depth)

| term | source | what it measures | scope |
|---|---|---|---|
| \(\lambda\) by group | [BJS, Prisoners in 2023](https://bjs.ojp.gov/document/p23st.pdf) | sentenced imprisonment: Black adults 1,218, white 231 per 100,000 (about 5×) | US, yearend 2023; population rate |
| skin color's own share, one step | [Pager et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/) | paired-tester hiring audit: callback penalty for a record 60% for Black applicants vs 30% for white | ~~Milwaukee~~ New York City 2004 (see dated note in 4b), hiring callback only |
| \(\ell\), \(E^{\text{scar}}\) | [Brennan Center](https://www.brennancenter.org/our-work/research-reports/conviction-imprisonment-and-lost-earnings-how-involvement-criminal); [Richmond Fed WP 21-11](https://fraser.stlouisfed.org/title/working-papers-federal-reserve-bank-richmond-3942/incarceration-earnings-race-604466); [RSF](https://www.rsfjournal.org/content/5/1/198); [PMC 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12382332/) | **conflicting**: lifetime $ lost larger for Black ($358,900) and Latino ($511,500) than white ($267,000); % of own expected earnings lost larger for white (59%) than Black (39%); a sibling design finds a wage gap only for Black respondents; a judge-assignment design finds no significant difference | different denominators; fixture F6 |
| initial conditions (birth class) | [Chetty et al., QJE 2014](https://www.nber.org/system/files/working_papers/w19843/w19843.pdf) | P(top quintile \| parents bottom quintile) = 7.5% US; 4.4% Charlotte vs 12.9% San Jose | 1980–82 cohorts, income at about age 30 |
| same quantity, other scope | [Chetty et al., AER P&P 2014](https://eml.berkeley.edu/~saez/chettyetalAEAPPNBER14.pdf) | 8.4% (1971 cohort) to 9.0% (1986 cohort) | income at age 26; fixture F7 |
| return on protection | [Alexander, Mazza & Scholz](http://www.kropfpolisci.com/rates.of.return.for.corps.from.lobbying.pdf) | $220 in tax savings per $1 of lobbying ($282.7M spent, $62.5B saved, 93 firms) | one provision (AJCA 2004 repatriation); who bore the $62.5B is not traced, so that bearer is UNLOCATED |

Fixtures F6 (USD vs percent of own baseline) and F7 (two Q1→Q5 figures from different cohorts and ages) both come out NOT_COMMENSURABLE in DRT. The disagreement among the sources is partly a denominator disagreement.

## 4b. Coverage of each source (added 2026-11-29)

Who each source covers, and who it drops, undercounts or estimates. This uses the PRT coverage rule (`docs/position_reasoning_v0.1.md`, check 3): a group outside a source's coverage is NOT_OBSERVED there, not zero. The sources were read at the depth of their methods sections, through an extraction pass, not cover to cover.

| source | frame and size | dropped, undercounted or estimated | what it means for this ledger |
|---|---|---|---|
| [BJS, Prisoners in 2023](https://bjs.ojp.gov/document/p23st.pdf) | National Prisoner Statistics administrative counts. All 50 states and the FBOP reported. 1,210,308 people sentenced to more than 1 year at yearend 2023. | Counts by race and Hispanic origin are estimates that combine NPS with the 2004 and 2016 prisoner surveys, NCRP and FJSP. People in local jails are outside the >1-year sentenced count. In six states with combined prison-jail systems, jail inmates are counted as prisoners. | The 1,218 vs 231 rates have an estimated race split (DERIVED, not a direct count by race). The per-100,000 denominator is a resident population count, whose coverage differs by group (PRT coverage table). |
| [BJS, Jail Inmates in 2023](https://bjs.ojp.gov/document/ji23st.pdf) | Annual Survey of Jails: 899 sampled jurisdictions representing 2,848, in 45 states. 92% response. | Nonresponse is weighted and missing items are imputed. Six combined prison-jail states are excluded (except 15 Alaska jails). FBOP facilities and police lockups are excluded. | The 552 vs 155 jail rates are survey estimates for 45 states. They are not a census count. |
| [Pager, Western & Sugie](https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/) | New York City, 2004. 250 entry-level jobs drawn from formal classified listings. Tester men aged 22–26. | Jobs found through social networks or other informal channels are not covered. No women, no other ages, no other places. The outcome is callback or offer, not wage or tenure. | The 60% vs 30% record penalty measures one step (hiring entry) in one city and year. Using it for another step or place is a hop (PRT check 2). |
| [Brennan Center](https://www.brennancenter.org/our-work/research-reports/conviction-imprisonment-and-lost-earnings-how-involvement-criminal) | Earnings from NLSY79 and NLSY97 with propensity-score matching. Population estimates use data through 2017. | The effect of jail on earnings is not studied. The race breakdown of felony convictions without prison is not estimated (BJS does not track probation by race). The lifetime model does not separate misdemeanor from felony. | The $267,000 / $358,900 / $511,500 lifetime figures cover imprisonment as modeled. Jail is NOT_OBSERVED. |
| [Richmond Fed WP 21-11](https://fraser.stlouisfed.org/title/working-papers-federal-reserve-bank-richmond-3942/incarceration-earnings-race-604466) | NLSY79 (born 1957–64), 1980–2014, about 9,600 individuals (4,747 male). CPS for earnings cutpoints. | Hispanic respondents and the military sample are dropped. People dropped from the supplemental sample in 1991 are removed. The CPS sample is restricted to white and Black respondents. | The 59% vs 39% figures are white vs Black only. Latino people are NOT_OBSERVED here, so Brennan's Latino figure has no counterpart in this source. |
| [RSF sibling study](https://www.rsfjournal.org/content/5/1/198) | NLSY97 (born 1980–84). Sibling analysis sample 4,035, about 45% of the survey. | Only respondents with a coresident sibling are included. The 12.3% not employed at their last interview are excluded from the wage models. 30% have their last interview before round 17 because of attrition. | The finding of a wage gap only for Black respondents holds for employed people with coresident siblings. It says nothing about people out of work. |
| [PMC judge-assignment study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12382332/) | Felony defendants in North Carolina (statewide) and Ohio (Franklin, Cuyahoga and Hamilton counties), cases filed 2002–2014, ages 18–50. IRS records 2000–2020. 464,919 defendant-cases. | Informal income not reported to the IRS is not captured. North Carolina excludes misdemeanors, drug trafficking and DWI. Ohio covers only randomly assigned cases, and only judges with at least 100 cases. The unit is the case, not the person. | The no-significant-difference result holds for formal earnings of felony defendants in two states. Informal income is NOT_OBSERVED. |
| [Chetty et al., QJE 2014](https://www.nber.org/system/files/working_papers/w19843/w19843.pdf) | Tax records. Core sample: children born 1980–82, 9,867,736. | See PRT coverage table: parents never filing can't be linked (about 95% linked); non-citizens in 2013 are excluded; zero or negative parent income excluded (1.2%); non-filers' self-employment income coded 0. | The 7.5% figure is for linked citizen children of parents with positive income. |
| [Chetty et al., AER P&P 2014](https://eml.berkeley.edu/~saez/chettyetalAEAPPNBER14.pdf) | Cohorts 1971–82: Statistics of Income cross-sections of about 0.1% of returns, representing about 88% of children per cohort and not restricted to citizens. Cohorts 1980–93: population records, citizens, about 95% linked. | Zero or negative parent income is dropped in both samples. Linking falls off after age 16. | The 8.4% (1971) vs 9.0% (1986) comparison crosses two different samples with different coverage and citizenship rules. This is a further reason F7 is not commensurable. |
| [Alexander, Mazza & Scholz](http://www.kropfpolisci.com/rates.of.return.for.corps.from.lobbying.pdf) | Public firms that mentioned the AJCA repatriation provision in 10-Ks (1,350), of which 476 repatriated. Amounts are known for 450. Lobbying was identified for 93. | Firms without foreign operations were deleted. Lobbying spend is estimated as a maximum, which the authors say likely overestimates initiative-specific spending. The other 357 repatriating firms are counted as not lobbying. Private firms are not covered. | The 220:1 return covers one provision for public firms. Because spend is a maximum, the ratio is more likely understated than overstated within this frame. Who bore the cost is UNLOCATED. |

### Dated notes, 2026-11-29 (corrections kept beside the original)

- **Pager row, scope.** The original said "Milwaukee". The linked study is Pager, Western & Sugie, New York City 2004. The 60% and 30% figures are confirmed in that study. In `core/position_gradient.py` the design string had also been inverted ("race varied, record held fixed"): race is the same within each team, and the record is rotated within the pair. Found while building the coverage table. The original is left struck through in §4, and the code carries a comment with the old values.
- **Chetty root, n.** The original said ">40 million children". The 1980–82 core sample is 9,867,736; about 44 million is the 1980–91 extended sample. Corrected in code with a comment.
- **AJCA root, instrument.** The original said "audited corporate tax disclosures". It is 10-K text search plus Senate lobbying filings. Corrected in code with a comment.

### Dated notes, 2026-11-29, from the read-depth audit (`docs/audits_2026_11/read_depth/RESULTS.md`)

These sit beside the lines above. Nothing above is removed.

- **PMC judge-assignment row, scope (C14).** The comparison in the source is Black vs **non-Black** defendants, not Black vs white: "Non-black defendants show somewhat larger cumulative losses ... differences are not statistically significant". The no-significant-difference result holds for that split only. The sample is also restricted to defendants "ever observed in the Social Security "Data Master-1" Database" (inner quote marks normalized from the source); anyone outside that file is outside the denominator. The 464,919 total is our sum of 306,254 (NC) and 158,665 (Ohio); the paper does not state it.
- **AJCA root, instrument: the correction above was an overcorrection (C27).** The authors' abstract reads "we use audited corporate tax disclosures". The original wording was theirs. The audited disclosures are in 10-K filings, so both descriptions hold. The code now reads "audited corporate tax disclosures (10-K) + Senate lobbying filings". The earlier correction was made from an LLM extraction pass, not a verbatim read.
- **AJCA author order (attribution).** The paper lists Alexander, Scholz, Mazza. "Alexander, Mazza & Scholz" in §4 and §4b is the wrong order. It is left in place with this note.
- **AJCA counts are inconsistent inside the source.** The introduction says 496 firms reported repatriating and 476 gave amounts. The methods section gives 1,350 mentioning, 476 repatriating, and amounts for 450. §4b follows the methods section. The source does not reconcile them, and neither do we.
- **Chetty root, n: the correction stands, with a qualification (C19).** The abstract does say "more than 40 million children". That describes the full data; the 7.5% statistic is computed on the 9,867,736 core sample. The original attached the full-data figure to a core-sample statistic.
- **BJS row, time hop inside the source.** The 2023 counts by race are split using ratio adjustments computed "once using the 2004 SISCF and once using the 2016 SPI". The 1,218 vs 231 rates are 2023 totals divided by 2004 and 2016 ratios.

## 5. What v0.1 does not do

- **It does not estimate any coefficient.** The demo agents (`born_low`, `born_mid`, `born_high`) are CONSTRUCTED. They show how the terms combine and that the checks fire. They are not findings about any group.
- **It does not attribute causes.** A group rate difference is not a measured skin-color effect. Paired-tester designs measure that share step by step (hiring has been measured; stops, bail, sentencing and lending need the same design). Until they do, the causal share stays PENDING.
- **It does not convert dollars of tax savings or lobbying into energy.** That needs the DCEA R13 dated rate, which this file argues must itself be position-scoped.
- **Functional forms are not assumed.** The model does not say how much \(\lambda\) a protection dollar buys. That enters as a declared \(\Delta\lambda\) coefficient with its own grade.

## 6. Next available measurements

- **\(E^{\text{guard}}\):** time-and-energy diaries, kept by the people carrying the load, for the energy spent avoiding risk. No instrument exists yet.
- **\(T_{i\to j}\) bearers:** for one documented externality (for example a permitted emission source), trace who receives it, using the DCEA chain method, so that the UNLOCATED share falls by measurement and not by assumption.
- **\(a_i\) by position:** extend the road-driver worker-side ledger (`docs/worker_side_ledger_road_driver.md`) to paired positions doing the same job.
- **Loss given event on one declared denominator:** re-express the F6 sources as energy (hours of earning capacity lost × \(a_i\)) before comparing them.

## 7. Purpose and how to contest a step (user direction, 2026-11-29)

This ledger takes no position on whether any term is right or wrong, and it assigns no blame. Its job is to stop treating these terms as if they were absent, because leaving out something that has an effect makes the accounting less honest. It records what is being looked at so that more information can be gathered on the gaps.

Any term can be contested. To contest one:

1. Find the step in the chain: the coefficient, its grade, its measurement root and scope (§4), or the denominator fixture.
2. Change only that step. Add a dated note beside the original, never an overwrite, stating what changed, how (new source, new scope, new denominator), and why.
3. Rerun `python core/position_gradient.py`. Anything downstream of the changed step updates or goes back to PENDING.

Each value should keep a chain from where it came from to where it is used, so that later work can find the weak step and improve accuracy there.
