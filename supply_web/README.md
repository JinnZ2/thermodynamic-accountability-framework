# Supply web: living things, forests, mines, trucks and bridges on one energy and mass ledger

**EXPERIMENTAL, week 1, 2026-12-29. Co-authored. CC0. Standard library only.** Not reviewed outside the Claude family yet.

```text
RESULT   4 cells laid. 1 closes, 3 are open. 2 seams: 1 disagrees, 1 has only one side filled
CLOSES   one person, one day: 2,791 kcal in, 2,823 kcal out and stored. Gap 32 kcal, 1.14%
OPEN     a Wisconsin forest stand: 28% of the measured energy is not placed
         the soil under it: 1 of 4 flows known
         a loaded truck, 1 km: 8.70 MJ of diesel in, 3.67 MJ to the wheels, 5.03 MJ not placed
LEAD     the soil chambers read more carbon out (887 g/m2/yr) than the tower reads for the whole forest (817)
```

Run: `python supply_web/web.py` · tests: `python supply_web/test_web.py` · print: [output.txt](output.txt) · numbers and sources: [web.json](web.json)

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

Not done: exergy; combined error per cell (one line stands in for it); layers 0, 1 and 4; any seam that agrees; an outside review.
