# Supply web: living things, forests, mines, trucks and bridges on one energy and mass ledger

**EXPERIMENTAL, week 1, 2026-12-29. Co-authored. CC0. Standard library only.** Not reviewed outside the Claude family yet.

```text
RESULT   4 cells laid. 1 closes, 3 are open. 2 seams: 1 disagrees, 1 has only one side filled
CLOSES   one person, one day: 2,791 kcal in, 2,823 kcal out and stored. Gap 32 kcal, 1.14%
OPEN     a Wisconsin forest stand: 28% of the measured energy is not placed        Res(t)
         the soil under it: 1 of 4 flows known                                     F_lit, F_root, F_w, dC_s/dt
         a loaded truck, 1 km: 8.70 MJ of diesel in, 3.67 to the wheels, 5.03 not placed   dQ_loss/dx
GAPS     18 symbols, each a rate that follows its surroundings, not a constant. See section 6a
SEASON   the forest's 28% split by season: VOID. No published split for Willow Creek was found
FLOOR    the forest floor's signal network: the share of broken links at which paths stop, q_c, is VOID. See section 6b
LEAD     the soil chambers read more carbon out (887 g/m2/yr) than the tower reads for the whole forest (817)
```

Run: `python supply_web/web.py` · tests: `python supply_web/test_web.py` · print: [output.txt](output.txt) · numbers and sources: [web.json](web.json) · gaps: [gaps.json](gaps.json), `python supply_web/gaps.py`

OBSERVED = measured, read at the source · DERIVED = arithmetic on those · PROPOSED = our choice · VOID = not measured or not found, never zero

## 1. The question this answers

The owner, by voice, 2026-12-29: "in the thermodynamics accountability, if there was a way of creating the web of supplies
of biological organisms all the way up to supply chains, to mines, to forests, to trucks, to infrastructure, uh, to bridges."
And: "a web that is so interconnected like that, it would have to be 3 or 4 dimensional. And how do we section that up so we
can start munching pieces and keep those pieces organized enough". And: "have anchor spots that if something down below
closer to physics doesn't line up, we can go up and attach, but yet keep the structure in place."

## 2. A cell

A cell is a control volume: a place, a period and an edge. Everything that crosses the edge is listed.

```text
              edge: place + period + one quantity
          ┌────────────────────────────────┐
 flow in ─►│  store: what is held           │─► flow out ─► the cell or place it goes to
 VOID  ─ ─►│  measured by its own route     │─ ► VOID, but on the list
          └────────────────────────────────┘
 gap = in − out − change in store
```

| A cell states | Rule |
|---|---|
| edge, place, time step | a number with no place and period can't be compared |
| one quantity | energy in joules, or the mass of one substance in kg. Never both in one book, never money |
| each flow | value or VOID, direction, kind (chemical, work, heat, radiation, latent), route, source, the cell on the other side |
| store | its change, measured by a route other than subtraction |
| losses | flows out like any other. Heat to the surroundings is listed, not dropped |
| tolerance | the line the gap is held to, and where that line came from |

```text
CLOSES    every listed flow and the store measured, gap inside the line
FLAGGED   the same, gap outside the line
OPEN      a flow, part of the store, or the line is VOID. No verdict; what isn't placed yet is printed
EMPTY     the store was worked out by subtraction, so the gap is zero by construction and shows nothing
```

**What closing doesn't show:** two missing flows that cancel, or a wrong number balanced by another. It also says nothing about
usefulness: joules always balance, and most of them leave as heat too cool to do work. Exergy (what could still do work)
isn't in this version.

## 3. An anchor point

One measured value with its source, date, place, route and tolerance. Everything else hangs off it. A model output, a
rule of thumb or a mean over many places isn't an anchor; it can sit in a cell as DERIVED.

(The circle-back rule uses "anchor point" for a decision that evidence didn't settle. Those are in [CHOICES.md](CHOICES.md), under the name "choice".)

## 4. A seam

Where two cells share an edge, each lists the crossing flow from its own side, by its own route.

```text
AGREES       two routes, same number inside the line
DISAGREES    two routes, different numbers. Both cells are flagged
ONE_SIDED    the other side is VOID: the next thing to fill
SAME_ROUTE   both sides copy one measurement. Looks like agreement, checks nothing
```

This is the consistency condition of a cellular sheaf, with the maps between cells reduced to unit conversion. Closing every
cell doesn't make the web consistent: the seams are a separate test. Meta's proposal for the same check on agents' dispatches is
in JinnZ2/JinnZ2, `dispatch/proposals/META-SHEAF1/`.

## 5. When something below doesn't line up

```text
1 FLAG     the cell, or both cells at a disagreeing seam
2 KEEP     every other cell's number, state and place. Ids are never reused or renumbered
3 LIST     what leans on the flagged cell, at any distance. Marked, not changed
4 GO DOWN  one layer, to the cells listed under it, largest unplaced share first
5 ATTACH   the corrected number, with a new source and date. The old one stays beside it, crossed out
6 RERUN    only then may a leaning cell change state
```

`web.py` does 1 to 4. Steps 5 and 6 are done by hand, in a pull request.

## 6. The dimensions

| Axis | What moves along it | Checked by |
|---|---|---|
| 1 Place | from one cell to the next one: stand, road, mill | seams |
| 2 Layer | from physics up: 0 conserved quantity · 1 single process · 2 organism, soil plot or part · 3 stand, mine, vehicle or structure · 4 route or region | a part can't exceed its whole |
| 3 Time | seconds for a tyre, a day for a body, a year for a stand, decades for a bridge | two cells meet only over the same window |
| 4 Quantity | energy, or one substance: carbon, water, iron, nitrogen | each has its own book; joined by a sourced factor (heat of combustion, heat of evaporation) |

A slice for one week fixes three axes and moves along the fourth.

**Embodied energy isn't a flow.** The joules spent making a steel beam don't cross the bridge's edge with it; its mass does. They are read
off the web by walking upstream. [DCEA](../docs/DCEA_v0.1.md) already does that walk for one output, as a tree. Added into a cell they'd be counted twice.

## 6a. A gap is a rate, not a constant

The owner, by voice, 2026-12-29: "at least mark it that these are the gaps and these, these are going to be differential equations. So place in a symbol in there at least."

Every VOID, every unplaced share, every seam that fails or has one side, and every cell still waiting has a symbol in [gaps.json](gaps.json).
Each entry holds its equation, what drives it, what isn't known, and the frozen number if one exists.

```text
G01  Res(t)      forest energy not placed    = R_n - G - S_a - H - LE  =  S_w + A + e     season, leaf state, wind, soil water
G02  S_w(t)      heat into standing wood     = integral of m_w c_w dT_w/dt dz              trunk temperature, water in the wood, frost
G03  F_lit(t)    litter carbon               = f_C dM_lit/dt                               autumn, wind, species
G04  F_root(t)   root carbon                 = k_m(T_s, w) C_root + E                      soil temperature and water
G05  F_w(t)      carbon leaving in water     = q c_C                                       rain, snowmelt, frost
G06  dC_s/dt     soil carbon store           = F_lit + F_root - F_CO2 - F_w                all of the above
G07  sigma_C(t)  soil cell's error line      = root of the summed squares                  instruments, patchiness, season
G08  dQ_loss/dx  truck energy not placed     = (m_f' LHV - P_wheel - dU/dt) / v            load, speed, engine, air temperature
G09  dW_road/dx  road and air side           = C_rr m g + rho C_dA (v + v_w)^2 / 2         road temperature, tyre pressure, wind, snow
G10  dF_C(t)     soil CO2 above the forest's = F_CO2 - R_eco, can't be above zero          soil temperature, still nights
G11  M_b(t)      bridge weight               dM_b/dt = added - removed - rust              salt, wetness, temperature, overlays
G12  dE_m/dm     mine energy per tonne       = (dE_m/dt) / (dm/dt)                         ore hardness, grade, grind size, pit depth
G13-G17          farm, kitchen, waste land, stream, refinery: balance only, no flows listed yet
G18  q_c(t)      forest floor signals        paths stop when q(t) >= q_c                    soil water, packing, isolation, too many signals at once
```

- **A frozen number carries where and when.** `gaps.read()` returns it only for the surroundings it was measured in. Asked for the forest gap in winter, or the truck's at an air temperature nobody recorded, it raises `ScopeMismatchError`. Three gaps have one: G01, G08, G10.
- **No number, no guess.** The other 15 read VOID. The tests refuse a new VOID that has no symbol.
- **OBSERVED / PROPOSED.** Balances and definitions are standard forms. The root line (G04), the forest gap's three-way split (G01) and the freezing term (G02) are PROPOSED. Each entry says which.
- Same convention as `physical_symbol.py` in explorative-math pull request 44: a named symbol with its equation, and a frozen value that fails loudly elsewhere.

**The forest by season.** Winter, spring, summer and autumn are each VOID. The site's own paper gives no split [S3], a 173-site study lists the forest but
prints no value for it alone [S11], and two papers and a thesis couldn't be opened; `gaps.json` lists each place. At 22 *other* sites the slope averages 0.66 in January-February and
0.80 in July-August [S10], so the gap does move with season there. That isn't this forest's number. The raw record (1998-2023, AmeriFlux) could settle it.
Heat in the wood should nearly cancel over a full year [S10], so it can shift the gap between seasons but can't fill a yearly one.

## 6b. The forest floor's signal network, G18

Roots, fungi, nematodes and larvae find each other by gradients in the soil, carbon dioxide among them. The owner's reading, by voice, 2026-12-29:
"I think there is a threshold when you end up with too many partners, not able, too many signals not being able to be found, too many
partners. There is a threshold where it just it crashes." And: "the way through the network has reached some ending point that it can't
get through the network anymore."

```text
IN STANDARD TERMS   a percolation threshold. q = share of links that can't be read. Paths across the floor stop at q_c
TWO WAYS TO IT      a signal is lost  ·  so many signals at once that none stands out
VALUE OF q_c        VOID for any forest floor. Not measured in anything found
STATE               PROPOSED, NOT TESTED
```

| Known | Where | Bears on it how |
|---|---|---|
| With extra carbon dioxide in the soil (15.8-18.5 against 1.7-2.6 mmol/mol), rootworm larvae couldn't find corn roots [S13] | soil tubs | for "too many signals": the same signal, too strong everywhere, hides the partner |
| One soil fungus stops spreading when food sites are over about 10 to 14 mm apart [S16] | lab plates | for a sharp limit. It is a spacing, not a share of links |
| A bacterial film passes a signal with 0.43 of its cells taking part; the model's limit is near 0.45 [S17] | lab | for a sharp limit in a living network. Not soil |
| Kinds of root fungi on pine islands: about 29 at the forest edge, 19 at 100 m, 14 at 1,000 m [S18] | California, field | against a sharp limit: a slow thinning |
| Soil carbon dioxide went from about 7,000 to 24,000 ppm between May and July [S20] | Rhinelander, Wisconsin | the background itself moves threefold in a season |
| More carbon dioxide in the soil dissolved more minerals: cations at 2 m up 271% [S21] | North Carolina, field | the same gas also moves calcium, magnesium and potassium. Each one by itself: VOID |

**The Wisconsin cutover, as a test.** The owner's observation: clumps left standing in yards had their soil degrade too, not only the cut land.
OBSERVED (owner), not a documented case. **No documented case was found** where the soil of an uncut clump was measured before and after it was
cut off, so that slot is VOID. The nearest records:

| Record | What was measured | What it can't say |
|---|---|---|
| 62 stands, northern Wisconsin and upper Michigan, 1950 to 2000; 38 with no sign of extensive logging [S22] | native plants per 20 m2 fell 18.5%, and the loss didn't follow soil pH or nitrogen | the stands sit in unbroken forest; no soil before and after |
| 94 stands, southern Wisconsin, 1950 to 2004 [S23] | native plants fell 23%. Logged or not made no significant difference | soil measured once; plants, not soil, are what declined |
| 82 stands, southern Wisconsin, 1950s to 2005 [S24] | the land around a stand came to matter more than the stand's own ground | plants only |
| 16 farm woodlots, Kickapoo valley [S25] | grazed ones had denser soil and thinner litter | cattle, not isolation |
| Farm woodlands, southern Wisconsin, 1951 [S27] | soil and plants. Couldn't be opened | the closest title found, so it's the next one to open |

Where it was looked for, and what couldn't be opened, is in [gaps.json](gaps.json) under G18.

## 7. One week's piece

```text
SIZE    one of:  one new cell with 6 flows or fewer  ·  both sides of one seam  ·  one VOID filled in an existing cell
DONE    the print changes, or the VOID now carries what was searched and why it stays empty
THEN    a review by another model family before the next piece leans on it
ORDER   a flagged cell first, then ONE_SIDED seams, then new cells next to a closed one
```

## 8. First anchor points, proposed

| # | Strand | Anchor value | Why first | State |
|---|---|---|---|---|
| 1 | One person, one day | 2,717 kcal of food in; heat, water, waste and tissue all measured [S1] | a working body sits somewhere on most chains in the web, and this book closes | C001 |
| 2 | One forest stand and its soil plot, Willow Creek, 45.8068 N 90.0808 W | 72% of available energy placed [S3]; 887 g C/m2/yr out of the soil [S4] | tower and soil instruments on the same stand; it hands on wood, water and carbon | C002, C003 |
| 3 | One loaded truck, one km | 24.5 L/100 km at 34.4 t [S5]; on the road at 65 mph, 7.9 mpg at 73,248 lb over 1,363 miles [S9] | touches fuel, road, bridge, cargo and driver at once | C004 |
| 4 | One bridge, I-35W Minneapolis | VOID: which weight? see below [S7] | weights and traffic are in a public investigation report | waiting |
| 5 | One iron mine, Minnesota | VOID: joules per tonne, measured at a named mine | opens the steel in the bridge and the truck | waiting |

**Bridge, a trap found on the way.** The report gives two additions as percentages: over 3 million lb = 13.4% (1977), about
1.13 million lb = 6.1% (1998). Those imply starting weights near 22.4 and 18.5 million lb, for a bridge that had only grown. DERIVED.
The two percentages can't share one base, so neither is an anchor until the drawings settle it.

**Mine, a number not used.** The federal profile's 94,400 Btu per ton is for a hypothetical mine worked out with cost software [S8].

## 9. The worked cell: one person, one day

```text
IN                          kcal      OUT AND STORED                        kcal
food                        2,717     heat measured by the chamber         1,817
warmth of the food             53     heat carried by water vapour           544
body protein used up           21     burned value of urine                  149
                                      burned value of faeces                 142
                                      body fat laid down                     171
                            2,791                                          2,823      gap 32 = 1.14% of 2,802 turnover
```

- **Measured:** the food, the heat, the water and the waste. Fat and protein are estimates worked out from the measured carbon and nitrogen, not from the heat, so the gap could have failed.
- **Assumed:** the line of 3%, taken from later human runs in other chambers [S2]. At 1% this cell would be flagged.
- **Weak point:** read from a 1967 reprint of the 1899 table, by machine, off a scrambled scan. Which row the 142 sits in was read two ways. The original hasn't been opened.
- **Not shown:** closing holds for this person, these days. In [S2], runs with little food disagreed by 8 to 23%.

**The truck, checked a second way.** Drag area 5.031 m2, tyres 5.5 N/kN, 34.4 t and 86.5 km/h give 3.60 MJ/km at the wheels, against
3.67 from the study's simulation. DERIVED; air at 1.2 kg/m3 is assumed. Both use the same drag and tyre values, so this checks the arithmetic, not the truck.

**The forest, read with care.** The 72% is the slope of a line through many short readings, not a yearly sum. The source names three
possible reasons for the gap and settles none. The soil-against-tower lead compares a 1999-2002 mean with the year 2000, and the source
itself says it could not explain why the two kinds of estimate differ.

## 10. Where it sits, and what isn't done

In this repository because the unit here is the joule and DCEA is here. `metabolic-accounting` closes books too, in its own unit (xdu); `formula-audit` checks dimensions,
and isn't wired in yet; `biological-load-accounting` in Mathematic-economics holds the driver's load, which belongs on the seam between C001 and C004.

Not done: solving any gap equation; the forest gap by season from the raw record; exergy; combined error per cell (one line stands in for it); layers 0, 1 and 4; any seam that agrees; an outside review.
