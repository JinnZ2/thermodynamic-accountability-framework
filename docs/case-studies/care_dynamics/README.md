# Care dynamics: one household, every hour in joules and money

Worked example. Co-authored. CC0. Status: numbers DERIVED, readings PROPOSED.
Version 2, 2026-12-30: corrected after one outside look (GPT, HOLD). What changed is in section 12. Version 2 itself has had no outside look.

```
OBSERVED  read at the numbered source        DERIVED  arithmetic on those
PROPOSED  a construction, open to a break    VOID     no measurement found, never zero
```

Scope stamp: United States, average diary days, three MODEL households. No real family is in here.
Run: `python3 care_ledger.py` (stdlib, phone). Print: `output.txt`. Gates: `python3 care_ledger.py --selftest`.

## 0. Result

```
1  JOULES HOLD AS LOAD. AS A PRICE THEY BREAK BETWEEN THE DESK AND THE HANDS, NOT AT CARE
   five hands-on jobs, care among them: pay per whole-body megajoule within 1.5x, pay per hour within 1.7x
   four desk jobs against a home care aide: 2.1 to 8.9x the pay for the same megajoule
   the gap is there whether the resting body is counted or not. Its size changes with the count
   DERIVED, nine jobs picked by hand

2  THE BALANCE MOVES WITH THE RULER, NOT WITH THE FAMILY
   same day, five rulers: the low side flips from hers to his and back                          DERIVED

3  CARE IS A FLOW THAT REVERSES
   an elder gives 0.8 h a day, later takes 2.5 to 4.2, with memory going 5.0 to 9.3
   the mother's day has 6.4 h left. The last case doesn't fit in it                             DERIVED

4  AVERAGE LOAD DOESN'T SHOW THE FAILURE
   a mother alone works 7.5 h a day, a partnered one 8.1. Hers is the home with one path:
   one lost day is 20% of its week's pay, against 9%                                            DERIVED

5  A BREAK-EVEN IS NOT A LOOP
   hours of job that pay for one hour of care, before tax: 0.70 at an aide's wage, 1.43 at an agency price    DERIVED
   whether care, job and pay run away in a loop hangs on two responses nobody has measured here               VOID
```

## 1. Why it sits in this repository

The rule here is that all measurements convert to joules. Care is a hard case for it, so it is a good place to try to break it.

```
what joules see that money drops     pregnancy, nursing, a night awake: real burn, no wage line
what joules above rest drop          watching, being the one who answers, worry: near zero EXTRA burn, a whole day pinned
what whole-body joules put back      time. At rest the body still burns 70 W, so this count runs like a clock with the effort added
```

A parent awake all night over a child burns 673 kJ more than one asleep [18]: 3 cents of electricity, $135 at a child care wage.
A sleeping child's monitor and a parent listening draw almost the same power. Only one of them can act.

**The price test.** Same body, same wages, same METs. Only the count changes.

| Job, one matching task [3] | MET | $/h [4] | $/MJ above rest | $/MJ whole body |
|---|---|---|---|---|
| Receptionist | 1.5 | 18.27 | 144 | 48 |
| Medical secretary | 1.5 | 22.08 | 175 | 58 |
| Executive secretary | 1.5 | 36.82 | 291 | 97 |
| Lawyer | 1.5 | 76.76 | 607 | 202 |
| Child care worker | 2.0 | 16.82 | 66 | 33 |
| Home care aide | 3.0 | 17.21 | 34 | 23 |
| Nursing assistant | 3.0 | 20.32 | 40 | 27 |
| Construction laborer | 4.0 | 22.66 | 30 | 22 |
| Carpenter | 4.3 | 29.12 | 35 | 27 |

| Highest over lowest | Above rest | Whole body | By the hour |
|---|---|---|---|
| Five hands-on jobs | 2.23 | 1.48 | 1.73 |
| Four desk jobs | 4.20 | 4.20 | 4.20 |

```
HOLDS EITHER WAY   four desk jobs, one burn, pay 4.2x apart. No count of rest can close that
                   a receptionist's hour burns less than an aide's and pays 6% more, a medical secretary's 28% more
DOESN'T HOLD       "care is where joules fail". Per whole-body megajoule the aide sits beside the laborer and the carpenter
OUTSIDE CHECK      the reviewer's six hands-on jobs, five of them the same, other tasks, May 2023 wages:
                   2.78 above rest, 1.64 whole body, 1.86 by the hour [30]
SENSITIVE TO       the task picked. Light care, 1.8 MET, puts the aide at $38, the hands-on spread at 1.69, the desk gap at 1.3 to 5.4x
CODES [3][31]      desk 11580, child care 05185, aide and nursing assistant 05200, laborer 11120, carpenter 11040. Light care is 05205
LIMITS             one task stands for a whole job, mid-shift rest left out, jobs picked by hand: a contrast, not a sample
UNPAID CARE        no wage at all, so no price per joule on any count
```

**PROPOSED:** care needs two entries, the way a power plant is paid for energy and separately for standing ready [21].

```
ENERGY      MJ above rest                                            countable
CAPACITY    hours held x how fast you must answer x what fails       hours countable, the last one VOID
```

## 2. Setup

```
joules   metabolic, above rest, not mechanical work: hours x (MET - 1) x own resting rate [1][2][3]
         MET values are the middle of three picks per line. No measured mix of tasks stands behind them
         resting: mother 70 W, father 88 W. Mean US adult, age 35 assumed
hours    diaries, all seven days averaged. Household 1: 2015-19, child under 6 [7]. Household 3: 2003-07, child 1 to 12 [14]
money    US median wages, May 2025 [4]: child care 16.82, cleaning 17.07, cook 17.98, aide 17.21, all jobs 24.51 $/h. Before tax
rule     a job sits with whoever does it. "Mother" and "father" are the columns the diaries print, not who should do what
"low"    this ruler values that side's day lower, by half the gap. It describes the ruler. Nobody owes it
```

Households 1 and 3 use different years and child ages. Compare inside a household, never across.

## 3. Household 1: mother at home, father full time, child under 6

| A day | Mother | Father |
|---|---|---|
| Home work, h | 7.96 | 2.54 |
| of it with or for the child | 3.80 | 1.25 |
| Home work, MJ above rest (range over MET choices) | 2.88 (1.96 to 4.50) | 1.22 (0.76 to 1.89) |
| The same as electricity [6], above rest / whole body | $0.14 / $0.24 | |
| Home work at hired wages | $136.93 | $43.66 |
| Paid job, h | 0.05 | 6.21 |
| Paid job, $ at the all-jobs median | $1.23 | $152.21 |

| Ruler, same day | Which side comes out low |
|---|---|
| Home work at a hired wage | his, $46.63 |
| The same, with both paychecks shared | hers, $28.86 |
| Hours, home and job | hers, 0.37 h |
| Joules, his job at a desk | his, 0.34 MJ |
| Joules, his job lifting | hers, 1.43 MJ |

```
SOLVENCY   hired bill for the home work $181 a day, pay $153  ->  118%. One paycheck can't buy the work behind it
           both parents full time                             ->   55%
```

## 4. Household 2: the same home with an elder

```
FLOW, h/day             elder -> home      home -> elder      left in her day      bill / pay
first                   0.83 [9]                               6.4 + 0.8            108%
needs care                                 2.54 to 4.17       3.9 to 2.3           146 to 164%      [10][11]
memory going, start                        4.96               1.5                  173%             [12]
memory going, 8 yr on                      9.30               2.9 h short          222%             [12]
```

"Left" is for meals, rest and everything else. All of the care is entered on her; on him the signs turn around.
Once care starts, 3 to 5 hours go into the elder for each hour the elder gave.

**The ruler reads relief backwards.** With 50 minutes of housework taken off her, the shared-paycheck ruler moves her side from $28.86 low to $35.97 low.
It pays for work done, so help arriving reads as a loss. DERIVED

**Half of severe dementia care is watching:** 6.1 of 12.3 h a day [13]. A joule count files it as rest.

**The average day isn't the design load.** 50% of days with dementia at home are better or worse than the day before [22].

```
good day 4.0 h      bad day 12.3 h      average 8.2 h, $140      sized to the bad day $211
good = mild, bad = severe, half and half: PROPOSED. No study found counts hours on each kind of day
```

## 5. Household 3: one mother, no second adult

| h/day [14] | One mother | Partnered mother | Partnered father |
|---|---|---|---|
| Home work | 4.17 | 5.23 | 2.65 |
| Paid job | 3.37 | 2.85 | 5.67 |
| Together | **7.53** | **8.08** | **8.32** |
| A child there, no partner there | 7.70 | 5.70 | |

```
HOURS SHORT   two parents' home hours minus hers: 2.0 to 3.7 h a day, $34 to $63
              two scenarios, not a measured shortfall of care
              low end: his third of the chores leaves with him, PROPOSED. High end: none does
              too high if   both parents counted the same hour with the child: one of them replaces both
              too low if    care ran under another activity: these diaries' hands-on line leaves it out [30]
              net direction: VOID. Done by others, bought, or not done: the split is VOID
BILL / PAY    86% for what she does herself, before any of those short hours is bought
COVER         one unpaid day: 20% of the week's pay. In a two-earner home: 9% [15]
              someone there for 24 h while she heals: $404, 1.9 workdays of median pay, for each day
```

With a child who has special needs, on top of ordinary care. Her day has 4.63 h left, all her rest included.

| Extra, h/day | | Left | Bill / pay |
|---|---|---|---|
| Autism, son or daughter 17 to 53, diaries [16] | 2.49 | 2.1 h | 138% |
| Hands-on and household, asked, 133 mothers, 1992 [17] | 5.60 | 1.0 h short | 203% |
| The same with the watching | 12.10 | 7.5 h short | 338% |

The watching can lie over other work, so the last row is an outer bound.

```
two adults      home <==== path A
                     <==== path B        one fails, the other carries more
one adult       home <==== path A        lower average load, nothing in reserve        PROPOSED
                                         an average of hours has no failure in it
```

## 6. One hour of care: do it or buy it

```
BREAK-EVEN   the highest price at which one bought hour of care pays for itself, for one more hour of job
             price = pay x (1 - tax on the next dollar) - paid leave she'd get by staying + later pay kept by working
             before tax, with no leave and nothing later: it sits where price / pay = 1
```

| Price / pay, before tax | Aide's own wage, $17.21 | Agency price, $35 [5] |
|---|---|---|
| All-jobs median, $24.51 | 0.70 | 1.43 |
| Women full time, $27.23 [15] | 0.63 | 1.29 |
| The same two, while the child's disability benefit falls 50 cents a dollar | 1.40, 1.26 | 2.86, 2.57 |

```
WHAT MOVES IT   tax          at 30% on the next dollar the aide's hour stops paying for itself at the all-jobs median
                paid leave   a day off with pay lowers the break-even, until the leave runs out
                later pay    the agency price pays only if an hour of job keeps $10.49 or more of later pay, $15.39 at 20% tax
```

The benefit falls between $2,113 and $4,101 of wages a month (one parent, one child, federal part, 2026) [19][20]. DERIVED, all of it a static choice.

**The loop is another question, and the price works on it the other way round.**

```
care on her up -> job hours down (a) -> pay down -> bought care down (b) -> care on her up

GAIN       a x b x pay / price          below 1 it settles, at 1 or more it runs          linear, PROPOSED
           a = job hours dropped for each hour of care added      VOID
           b = share of the lost pay that had been buying care    VOID
CEILING    a = b = 1:   1.42 at an aide's wage   0.70 at an agency price
```

At the dearer price each lost dollar takes less bought care with it, so this loop can't run on its own. At an aide's wage it can, only if a x b is over 0.70.
A dear price does something else: it stops the care from being bought in the first place.
Limit: a job is often lost whole, not by the hour, and a straight line doesn't show that.

Measured beside it: mothers of children with autism earn 56% less than mothers of children with no health limits, no difference was found in fathers' pay, and the family's income is 28% lower [23].
That fits a second paycheck working as a brake, and doesn't prove it. The same split for a mother on her own: VOID.

## 7. Where the evidence went the other way

- A mother alone doesn't have a longer day, less sleep or less rest **on average**. The short end is fuller: 43.5% get under 7 h of sleep, against 31.2% of mothers in two-parent homes [24].
- With age, schooling, job and number of children held level, single and married mothers give the same hours of child care, 1 to 2 minutes apart [25].
- Joules price hands-on work better than expected. Counted whole, they fit those five jobs about as closely as hours do, and care sits among them.
- Once his paycheck is on the same books, "she does it all unpaid" flips to her side low. It is the ruler that decides.
- 207 mothers of children with autism in Western Australia, 43 of them single: no difference in stress, hardly any in hours [26].

## 8. Against this repository's own number

`audit_gdp()` in `calibration/metrology_audit_thermodynamic.py` puts 45 paid and 85 unmeasured hours a week on one woman, with no source given.

| h/week, child under 6 | Job | Home work | With awake watching [8] |
|---|---|---|---|
| Mother at home | 0 | 56 | 82 |
| Mother with a full-time job | 34 | 35 | 60 |
| The demo | 45 | 85 | |

The 85 is near the mother at home and the 45 is near the mother with a job. The diaries don't put both on the same average week.
Not in the diaries' count: planning in the head, the night, appearance and emotional labor, all named by the demo.
So the demo's shape can stand and its total isn't supported here. Nothing in that file is changed by this example. DERIVED

## 9. VOID

| Slot | What is known |
|---|---|
| Watch by night, asleep but listening | no count for parents |
| Energy of worry and alertness in a parent | no study found |
| Reading the body for someone who can't report hunger, pain, thirst | no study counts it as its own hours |
| Injury rate of family caregivers | the US injury count leaves them out [27] |
| What an elder passes on | no hours, no wage. Simeulue Island, 2004: 7 deaths of 80,000, with a handed-down story telling people when to run [28][29] |
| Choosing every day what to leave undone | no table has it |
| Hours of care on a good day against a bad day | no study found |

## 10. What would break it

| Claim | Broken by |
|---|---|
| Pay per megajoule breaks between desk and hands | desk and hands-on jobs landing in one narrow band per whole-body megajoule, in a full wage table with measured task mixes |
| Care is priced like other hands-on work | care jobs sitting apart from the other hands-on jobs in that same table |
| Care needs a capacity entry | care outcomes that follow energy or active hours alone, with watching taken away and nothing lost |
| One path, no reserve | lone-parent homes losing no more care or pay than couples in the week after the adult is ill or hurt |
| Break-even at price / pay = 1, before tax | parents above and below it buying care and cutting job hours alike, with tax, leave and later pay held level |
| Dearer care gives the loop less gain | job hours falling further per added hour of care where hired care costs more |
| Hours short, 2.0 to 3.7 h | a recent diary table for lone parents, matched on number of children, closing the gap |

## 11. Anchor points

A choice the evidence didn't settle, and when to come back to it.

- **This repository, not Mathematic-economics.** The example tests a joule rule, which is this one's. Come back if the settlement tables grow into an economics piece of their own.
- **No main ruler.** Come back if a study separates how much of a care wage is skill and how much is not.
- **His third of the chores leaves with him.** Shared lines split three ways. Both ends are printed.
- **Nine jobs in the price test, picked by hand.** Come back with every occupation in the wage table and measured task mixes.
- **A straight-line loop.** Come back when someone measures job hours lost per hour of care added.
- **Good day = mild, bad day = severe.** Come back when someone counts both in one person.
- **Agency price as "bought care".** Come back with prices paid to privately hired helpers.

## 12. What the first outside look changed

GPT, 2026-12-30, verdict HOLD: the arithmetic reproduces, the energy spread hangs on the count, the break-even left out tax, leave and later pay [30].

| Version 1 said | Now |
|---|---|
| Joules fail as a price of care: $33 to $222 for one megajoule above rest | Withdrawn. That 6.6x spread is 2.2x with the resting body counted. Two pairs in it also priced different tasks at one and the same wage, so part of it was built in. That second fault was found while rerunning the first |
| The loop turns where price / pay = 1 | Withdrawn. That is a break-even, before tax. The gain of the loop runs the other way with price, found while rerunning |
| Left behind, 2.0 to 3.7 h | Two scenarios, with one reason each way why it could be off |
| Middle MET values, no note | Marked as a choice |
| Everything else | Unchanged. All of version 1's other numbers print the same |

## Sources

[1] CDC, body measurements, https://www.cdc.gov/nchs/fastats/body-measurements.htm
[2] Mifflin 1990, https://doi.org/10.1093/ajcn/51.2.241
[3] 2024 Compendium of Physical Activities, https://pacompendium.com/home-activities/
[4] BLS occupational wages, May 2025, national medians, read December 2026, https://www.bls.gov/data/. BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.
[5] CareScout, 2025 medians, https://www.carescout.com/cost-of-care
[6] EIA, Short-Term Energy Outlook, December 2026, US average price to homes, 18 cents
[7] BLS time use 2015-19, table A-7B, https://www.bls.gov/tus/tables/a7-1519.htm
[8] BLS time use 2025, table 10, all women with a child under 6, https://www.bls.gov/news.release/atus.t10.htm
[9] Ralph, Smart, Taylor 2015, https://trid.trb.org/view/1336842 (abstract; compares two kinds of homes, not before and after)
[10] Lei, Leggett, Maust 2022, https://pmc.ncbi.nlm.nih.gov/articles/PMC10023280/ (adult children who also have a child at home; a third live with the elder)
[11] Gerontologist 2026, https://doi.org/10.1093/geront/gnag150, table 2 (adult children living with the parent)
[12] Alzheimer's Association 2026, https://doi.org/10.1002/alz.71345 (all family caregivers together)
[13] Haro and others 2014, https://pmc.ncbi.nlm.nih.gov/articles/PMC12880390/ (France, Germany, UK; asked, parts can overlap)
[14] Drago 2009, Monthly Labor Review, tables 1 and 3, https://www.bls.gov/opub/mlr/2009/10/art3full.pdf (some lone mothers share a home with another adult)
[15] BLS, usual weekly earnings 2025, table 7, https://www.bls.gov/news.release/wkyeng.t07.htm (hourly = week / 40)
[16] Smith and others 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC2826850/
[17] Brust, Leonard, Sielaff 1992, https://doi.org/10.1111/j.1525-1446.1992.tb00097.x (abstract; the split is given in https://journals.sagepub.com/doi/10.1177/1367493511420186)
[18] Jung 2011, 7 adults, https://doi.org/10.1113/jphysiol.2010.197517
[19] SSA, how a parent's income counts, 2026, https://www.ssa.gov/ssi/spotlights/spot-deeming.htm
[20] Break-even chart, 2026, https://nosscr.org/wp-content/uploads/2025/10/SSI-DEEMING-CHART-2026-2.pdf
[21] FERC, capacity markets, https://www.ferc.gov/understanding-wholesale-capacity-markets
[22] Michalowsky and others 2024, https://doi.org/10.1016/j.jval.2024.04.010 (52 pairs, 14-day diary, Germany)
[23] Cidav, Marcus, Mandell 2012, https://pmc.ncbi.nlm.nih.gov/articles/PMC3356150/
[24] CDC, Data Brief 230, https://www.cdc.gov/nchs/products/databriefs/db230.htm (2013 to 2014, only adult in the home)
[25] Pepin, Sayer, Casper 2018, https://pmc.ncbi.nlm.nih.gov/articles/PMC6560646/
[26] McAuliffe and others 2017, https://doi.org/10.1007/s10803-017-3240-z
[27] BLS, https://www.bls.gov/iif/additional-resources/about-soii-case-and-demographics-characteristics.htm
[28] McAdoo and others 2006, https://doi.org/10.1193/1.2204966
[29] Sutton and others 2020, https://doi.org/10.3390/ijerph17217764
[30] First outside look, https://github.com/JinnZ2/JinnZ2/pull/1386, dispatch/returns/WO-CARELEDGER1/GPT.md (not merged on 2026-12-30)
[31] 2024 Compendium of Physical Activities, occupation, https://pacompendium.com/occupation/
