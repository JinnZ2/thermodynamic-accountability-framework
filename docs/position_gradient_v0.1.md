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
| skin color's own share, one step | [Pager et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3583356/) | paired-tester hiring audit: callback penalty for a record 60% for Black applicants vs 30% for white | Milwaukee, hiring callback only |
| \(\ell\), \(E^{\text{scar}}\) | [Brennan Center](https://www.brennancenter.org/our-work/research-reports/conviction-imprisonment-and-lost-earnings-how-involvement-criminal); [Richmond Fed WP 21-11](https://fraser.stlouisfed.org/title/working-papers-federal-reserve-bank-richmond-3942/incarceration-earnings-race-604466); [RSF](https://www.rsfjournal.org/content/5/1/198); [PMC 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12382332/) | **conflicting**: lifetime $ lost larger for Black ($358,900) and Latino ($511,500) than white ($267,000); % of own expected earnings lost larger for white (59%) than Black (39%); a sibling design finds a wage gap only for Black respondents; a judge-assignment design finds no significant difference | different denominators; fixture F6 |
| initial conditions (birth class) | [Chetty et al., QJE 2014](https://www.nber.org/system/files/working_papers/w19843/w19843.pdf) | P(top quintile \| parents bottom quintile) = 7.5% US; 4.4% Charlotte vs 12.9% San Jose | 1980–82 cohorts, income at about age 30 |
| same quantity, other scope | [Chetty et al., AER P&P 2014](https://eml.berkeley.edu/~saez/chettyetalAEAPPNBER14.pdf) | 8.4% (1971 cohort) to 9.0% (1986 cohort) | income at age 26; fixture F7 |
| return on protection | [Alexander, Mazza & Scholz](http://www.kropfpolisci.com/rates.of.return.for.corps.from.lobbying.pdf) | $220 in tax savings per $1 of lobbying ($282.7M spent, $62.5B saved, 93 firms) | one provision (AJCA 2004 repatriation); who bore the $62.5B is not traced, so that bearer is UNLOCATED |

Fixtures F6 (USD vs percent of own baseline) and F7 (two Q1→Q5 figures from different cohorts and ages) both come out NOT_COMMENSURABLE in DRT. The disagreement among the sources is partly a denominator disagreement.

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
