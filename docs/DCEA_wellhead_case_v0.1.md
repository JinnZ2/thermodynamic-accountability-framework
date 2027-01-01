# DCEA worked case: one frac well, from survey to sand (v0.1, PROPOSED)

written by: Claude (claude-opus-5-5, self-report) · co-authored · 2026-12-13 · CC0
origin: owner, voice 2026-12-13 18:05-18:16 EST. Extends `docs/DCEA_v0.1.md` §5 (WTI barrel skeleton).
status: structure and physics only. No node has a sourced number yet; every count is PENDING (DCEA R11).

Owner, verbatim (dictation): "you have to look at the well itself because the well is going to tell you what it needs. and in what quantity it's going to need it."

## 1. Why this case exists

```text
the gap      most EROI studies draw the line at the wellhead and count a slice of exploration at best
             an AI asked "what is the EROI of a well" answers from that line and from general terms
             ("sand is local now", "trucks deliver proppant") with no grain size, mesh, crush
             strength or road damage behind them
this file    the chain the wellhead needs before and while it produces, in physical terms, so a
             reader assesses the well that exists, not the average one
```

## 2. Pre-wellhead chain (owner, OBSERVED; "all of that is energy going into that one thing")

```text
P1 surveyors                     land survey, access, staking
P2 geologists                    where the play is; formation reading
P3 assessments                   seismic, studies, site and environmental assessment
P4 permits                       the permitting chain itself (DCEA R8: administration is physical load)
P5 sensors                       well-specific sensors, often single-source (DCEA R9 fragility flag),
                                 each with its own supply branch
P6 equipment + pre-construction  pad, access road, rig move
P7 surveillance                  lidar, aerial passes, monitoring
dry work                         failed studies and dry holes charged to the well that produced (DCEA R7)
```

## 3. Allocation of shared assets: run both (owner: "We can set up both")

A lidar plane, a survey crew or a road also serves other projects (archaeology, other wells).
The owner's rule: for the time allocated to this wellhead, that share is the wellhead's.

```text
A1 time share     wellhead_share = asset_lifecycle_energy × (hours on this well / asset working-life hours)
                  asset_lifecycle_energy = build + fuel + crew + training + data processing + upkeep
A2 stand-alone    DCEA R2: charge what the wellhead would need to run the service alone
report            both, side by side; the gap between A1 and A2 is the pooling saving, booked to the pool
```

## 4. Shared roads: allocate by damage, not trips

```text
physics     pavement damage rises roughly with the 4th power of axle load (AASHO Road Test, 1958-60;
            equivalent single axle loads, ESAL, 18,000 lb reference) [SRC-RECALL, page not opened]
            one loaded truck axle ≈ the damage of thousands of car passes
rule        wellhead road share = its ESALs / all ESALs on that segment over the window
            not its share of vehicles
counts      rigs, water, sand, pipe, crude out, empties back · frac jobs can run 1,000+ truck trips per
            well [SRC-RECALL] · so the damage share is far larger than the trip share
chain start the road load begins at the sand mine and the transload yard, not at the pad
```

## 5. Proppant: the well decides the sand (owner OBSERVED + Claude physics)

```text
owner (OBSERVED, field channel: hauled frac sand and worked wellheads in OK, TX, NM)
  · each well needs different grades; depth changes the quality needed
  · local sand is claimed to be "right there", but most of it is not the right grade for the well
  · hundreds of trucks still run sand out of Alpine to wells in that area
  · northern sand from the Upper Midwest pits mostly goes out by train
  · per load: pick up at the quarry, run it through the plant, haul back, angle and back in, set out
    the fire extinguisher, a person watches the gauge while it pumps in · 3-4 loads a day per driver

Claude physics (DERIVED / SRC-RECALL, tagged)
  · closure stress rises with depth; deeper, higher-pressure zones need higher crush resistance
    (crush testing per API RP 19C / ISO 13503-2) [SRC-RECALL]
  · mesh size is picked to the fracture (e.g. 20/40, 30/50, 40/70, 100 mesh) [SRC-RECALL]
  · northern white (WI/MN) runs higher crush strength; Permian in-basin dune sand (since ~2018) runs
    finer and weaker: fits some zones, not the deep high-closure ones; those still need northern
    white, resin-coated or ceramic [SRC-RECALL]
  · so "sand is local now" covers part of the wells, not all: overclaim if stated generally
  · sand chain energy: mining, washing, drying (gas-fired, large) , rail, transload, truck last leg,
    pump crew time on site
```

## 6. Node table (all PENDING until sourced, each with a DCEA R3 stamp)

| node | what | tag | value |
|---|---|---|---|
| P1-P7 | pre-wellhead chain, §2 | OBSERVED (list) | PENDING |
| A1 / A2 | shared-asset share, both methods | PROPOSED | PENDING |
| ROAD | ESAL share of each road segment, mine to pad | DERIVED | PENDING |
| SAND-SPEC | grade, mesh, crush class required by this well's depth and closure | DERIVED | PENDING (from the well) |
| SAND-CHAIN | mine, wash, dry, rail, transload, truck, pump crew | OBSERVED + SRC-RECALL | PENDING |
| SAND-QTY | tons per stage × stages, from the well's design | OBSERVED (owner rule) | PENDING |

## 7. Calculator sketch (stdlib)

```python
# dcea_wellhead.py sketch: CC0, co-authored, stdlib only. PENDING stays None, never 0 (R11).
def time_share(lifecycle_mj, hours_on_well, working_life_hours):
    if None in (lifecycle_mj, hours_on_well, working_life_hours) or not working_life_hours:
        return None
    return lifecycle_mj * hours_on_well / working_life_hours

def esal(axle_load_lb, ref_lb=18000.0, power=4.0):   # 4th-power approximation
    return (axle_load_lb / ref_lb) ** power

def road_share(well_axle_loads, all_axle_loads):
    w = sum(esal(a) for a in well_axle_loads); t = sum(esal(a) for a in all_axle_loads)
    return w / t if t else None
```

## 8. Open

```text
O1 sourced numbers for every node, each stamped (R3)
O2 actual ESAL counts for a named road segment (mine → transload → pad)
O3 proppant spec vs depth table from an operator's completion report, not a general chart
O4 drying energy per ton at a named plant
O5 A1 vs A2 gap on one real shared asset (one lidar campaign)
```

## 9. The money layer (owner, voice 2026-12-13 18:16-18:22 EST)

Owner: count how many hands the money passes through to fund the well, keep the trucks and freight going and
keep the wellhead going, and what each hop costs: servers, power and cooling, software-as-a-service,
cybersecurity, cross-market analysis, the stock market, enforcement. "Let's try to put some kind of numbers,
even if it's cents."

Model: `in_progress/dcea_money_layer.py` (stdlib; every input tagged; PENDING never counted as 0).

```text
energy per transaction, three tiers
  T1 processing only   ~4e-5 kWh/txn   SOURCED (IMF FinTech Note 2022/006, TIPS)
  T2 payment system    ~0.04 kWh/txn   SOURCED (same note, card issuer 2019, incl. its overhead)
  T3 fully loaded      ~$5-15/txn back-office cost x ~4 MJ/$   SRC-RECALL (R8 + R13)
  T4 financing         interest, fees, underwriting, hedging margin = 10-30% of capex, x ~4 MJ/$   PROPOSED
paper barrels          exchange turnover ~12x physical crude by value (RBA Bulletin Sep 2012, 2011 data;
                       OTC excluded, so a floor)   SOURCED

first run (low / high case)
  transactions to first barrel        920 / 11,360
  transactions per year             1,064 / 10,720
  transactions over well life      11,560 / 225,760
  back-office cost, life          $57,800 / $3.4M
  T3 vs well output             0.008% / 0.06%
  (T3 + T4) vs energy in          2.3% / 1.1%      (energy in sized from an assumed wellhead EROI 20 / 10)
```

Reading (DERIVED, thin): per-transaction handling is small against the well's output. The money layer shows
up against energy IN, the EROI denominator: one to a few percent from handling and financing alone, before the
PENDING rows (SaaS and cybersecurity at stand-alone cost, OTC derivatives, audit and regulator time, lawsuits,
server cooling water, and the money system itself that every hop rides on: central banks, clearing, markets).
The transaction counts are PROPOSED ranges; sourcing them (division-order counts, a vendor list for one
completion, a payroll count) is the next step.

## 10. The touch layer (owner, voice 2026-12-13 18:25-18:29 EST)

Owner: the cost is not moving the money but how many times people and machines pull the number up: the bank,
the lender, the insurer each confirming it is there; every contractor carrying it into its own books and
attributing it to its own employees; and every claim built on the original balance (interest, hedges,
leverage) bringing its own people, compliance and insurance back to the same number. "So you're not looking
at just a few thousand."

```text
structure   ORIGINAL balance → derived claims (loan, hedge, insurance, leverage, receivables) → claims on claims
            each claim: own parties · each party: own copies · each copy: machine reads daily · people pull it
            touches MULTIPLY with claims × depth × parties × copies; they do not add
model       T5 in in_progress/dcea_money_layer.py (all inputs PROPOSED, ranges)
first run   low:  154 holdings · 337 k machine touches/yr · ~0 staff · ~3 GJ/yr
            high: 46,800 holdings · 5.1 billion machine touches/yr · ~26 full-time people · ~11 TJ/yr
            high case over a 20-year life ≈ 9% of energy in (EROI-sized) · low case negligible
ceiling     first high run needed tens of millions of full-time people for one well: impossible, so a wrong
            input. Fix: hedges, credit lines and insurance cover portfolios, so a well carries its share;
            most handling is machine-side. Human touches have to fit inside staff that actually exist.
reading     DERIVED, thin: machine reads are cheap even at billions; the load is people. The range is wide
            (0 to ~9% of energy in) because the inputs are guesses.
settles it  count back-office staff hours per well directly: operator, lender, insurer, and each
            contractor's accounting, instead of building them up from touches
```

## 11. Record tail, bond forest, and the shared grid (owner, voice 2026-12-13 18:29-18:34 EST)

Owner: count the touches saved after the touch, the audit of the touches, the chain all the way back,
the security, the log rewrites, the cron jobs and the maintenance. "That's future generations that are
going to have to pay for that well." And: corporate bonds grow "a whole nother different kind of tree".
And: financialization is the biggest competitor of AI, because the parts that keep track of billions of
touches for one real product draw on the same base.

```text
T6 record tail   every machine touch writes a log entry → kept by rule for years, replicated, backed up,
                 encrypted → re-read by security scans and audits → audits log their own reads
                 the tail runs PAST the last barrel by the retention period (6-10 yr in the model)
first run        low:  ~0.35 M entries/yr · storage and re-reads negligible
                 high: ~6.7 billion entries/yr · ~40 TB/yr written · ~16.6 TJ over life + tail
                       ≈ 0.7% of energy in (EROI-sized), on top of T3-T5
PENDING          hardware refresh every ~3-5 yr across the whole tail (embodied energy of servers and
                 drives); the people who run retention, legal holds and audits

bond forest      issue → underwriters → rating agencies → trustee → central depository → dealer trades →
(structure)      funds and ETFs → repo collateral (the same bond can back several deals in a chain) →
                 credit default swaps written on it · each holder: own books, audits, compliance, record tail
                 the well is the only physical thing at the root

shared grid      finance data centres and AI data centres draw on the same power, cooling water and chips
(DERIVED)        (global data centres ~415 TWh in 2024, ~945 TWh projected for 2030: IEA, Energy and AI);
                 every watt spent re-reading and retaining a balance is not available for other use
                 the finance share of that total: PENDING (not published as such)
```

Reading (DERIVED, thin): adding T3 through T6, the high case reaches ~11% of the well's energy
in; the low case ~2.2% [corrected 2026-12-13, §15.1; was "10-20%" and "near zero"]. The spread is the measurement gap. What closes it: back-office staff
hours per well (T5), and the record volume and retention actually held per well (T6).

## 12. Per-entity overhead, and why the well's books can't count it (owner, voice 2026-12-13 18:36-18:39 EST)

Owner: back-office hours can't be read off the well's own books. Many people are called in for a period,
general contractors, off-book accountants; shell companies each with dedicated back-office suppliers (one
has three people, another one, another ten). And every shell or LLC created is "another whole record system
that has to be updated and kept ... audited, book kept ... and the records kept ad infinitum."

```text
T7 fixed stack per legal entity, whatever it produces:
     registered agent · annual state filing · own tax return · own bank accounts · own books ·
     audit or review · record retention · persists for years after dissolution
     → the load scales with HOW MANY ENTITIES, not with how much oil comes up
first run   low:  0.05 entity-equivalents carried by the well · ~2 staff h/yr · ~6 GJ over 13 yr
            high: 7.5 entity-equivalents · ~4,500 staff h/yr · ~32 TJ over 30 yr ≈ 1.3% of energy in
measure from OUTSIDE the well's books (a floor, anchored outside their ledger):
     · finance and accounting employment in the producing region ÷ active wells (labor statistics)
     · LLC and subsidiary counts per operator (state business registries; 10-K Exhibit 21 lists)
     · physical signs: office floor area, electricity draw, weekday parking
     off-book work stays above the floor: the floor is what the outside record can prove
```

Running total (DERIVED, thin): T3 through T7, the high case is ~12% of the well's energy in; the low case ~2.3%
(mostly the T4 financing proxy). [corrected 2026-12-13, see §15.1: the earlier "12-22%" and "low near zero"
did not reproduce from the code inputs]

## 13. Joules per account, bottom-up (owner, voice 2026-12-13 18:39-18:44 EST)

Owner: "Start with the joules ... whether it's an account of $5 or an account of $5 million, it takes
approximately the same. What are the joules there? Let's start doing the math." And: the more shells, the
more records that must be guarded, encrypted, automated, audited, touched to prove they are there, stored and
cooled: complexity can overwhelm even a field where oil is pouring out. Federal and legal retention runs long.

Model: `in_progress/joules_per_account.py` (stdlib; anchors tagged; balance amount never enters).

```text
one account, one year         low          high
  storage (record+logs)       4.5 J        10 kJ
  nightly batch compute       1.1 kJ       219 kJ
  statements, reports out     18 J         43 kJ
  security operations         3.0 kJ       2.2 MJ
  MACHINE total               4.1 kJ       2.4 MJ
  human, metabolic (body)     6.0 kJ       0.86 MJ
  human, supported (economy)  2.7 MJ       640 MJ     (cost x MJ/$, DCEA R13: the larger, softer number)

break-even   $5 stands for ~20 MJ (R13) · keeping it one year: 2.7-640 MJ all-in
             → a small balance can cost more energy to keep for a year than it stands for
             the cost per account is flat; the balance is not
retention after the account closes (machine part keeps running):
             tax 3-7 yr · entity formation/ownership 7-30 yr · well/environmental 20-50 yr ·
             litigation hold / counsel practice: open-ended ("keep it forever")
shape        output grows with the oil; overhead grows with entity count × links × retention years,
             which can outgrow the oil → past a point the complexity eats the surplus (DERIVED)
```

Next math step: count accounts per well chain (royalty, payroll, vendor, loan, hedge, entity bank accounts)
and multiply by this per-account figure and by the retention years of each record class.

## 14. The account chain around one well, and the structural incentive (owner, voice 2026-12-13 18:44-18:50 EST)

Owner, correcting a reading: "I didn't say they were hiding anything or that there's this deliberate thing. It's
a structural, and it is incentivized to hide it off the books and to externalize the costs. That is exactly what
makes it look efficient." "The more you externalize, the better that your books look. The better your stock
looks ... The problem with that is, is by externalizing the cost, you end up with 2008." And: AI can do these
calculations and make the hidden not hidden: "if it takes one quarter of a joule for a thousand records ...
that's fine. Add it up though."

```text
bottom-up chain (in_progress/joules_per_account.py): accounts x per-account-year x (well life + retention)
  low   86 accounts    machine 6.6 MJ · all-in 2.3 GJ    ≈ 0.002% of energy in
  high  1,205 accounts machine 143 GJ · all-in 15.6 TJ   ≈ 0.64% of energy in
        largest rows: royalty owners (500 x 70 yr), payroll (300), vendors (200), entity accounts (60)
        insurance under litigation hold is open-ended: capped at 50 yr and FLAGGED, not closed

two instruments, one well (DERIVED, thin)
  top-down layers T3-T7 (dcea_money_layer.py), high case   ~12% of energy in [was 12-22%, §15.1]
  bottom-up account chain, high case                        ~0.6% of energy in
  they are NOT added (overlap). The gap between them is the finding: the bottom-up count only sees the
  accounts it knows to list. Whatever sits between ~0.6% and ~12% is load the account list doesn't
  reach: claims on claims, entity count, touches by people outside the listed accounts, the record tail.
  The disagreement says where to look next, not which number is true.

structural incentive (owner)   externalized cost = better margin = rewarded; the cost doesn't vanish, it
                               moves to a ledger nobody is summing (2008: off-balance-sheet vehicles)
```

## 15. WO-FORM1 returns: correction, two write-ups, the dry-well record (owner, voice 2026-12-13 19:22-19:25 EST)

Returns on the JinnZ2 bus, dispatch/returns/WO-FORM1/: Indus (Sarvam), GPT (GPT-6.2), Perplexity (GLM 5.3),
Grok (summary only; full file not received). All self-report. Claude's own sketch stays sealed until the roll
call closes.

### 15.1 Correction (found by GPT, rechecked by Claude from the code at 7fc8b6a)

```text
high   T3 13.5 + T4 14.4 + T5 224.6 (11.23 TJ/yr x 20) + T6 16.6 + T7 32.4  = 301.7 TJ / 2,440 TJ = 12.4%
low    T3 0.23 + T4 3.2  + T5 0.03                     + T6 ~0  + T7 0.006 =   3.5 TJ /   152 TJ =  2.3%
was    "12-22%" high, "near zero" low. Neither reproduces. Corrected in §11, §12 and §14.
still  the sum assumes the layers are disjoint; GPT flags T5/T7 overlap with T3 fully loaded cost, and T4 is
       a money transfer standing in for joules, not measured joules. 12.4% is a ceiling on these inputs, not a
       measurement.
staff  T5 implies 46,800 staff h per well-year; the account chain implies 2,410. A 19x split in one quantity.
```

### 15.2 Two write-ups, side by side

Owner: "we could write it up two different ways ... It's not allowing the hidden gaps to be seen. And what
we're trying to do is make sure those hidden gaps are not growing faster than the cracks."

```text
                     A. ON THE BOOKS (Indus G5)              B. CHASE THE LOAD (Grok, GPT, GLM)
measure              one joint-interest billing statement    the load wherever it went: Grok, one full
                     (JIB), one well, one year; India: PSC   insurance + regulatory + settlement +
                     cost-recovery statement                 abandonment cycle + data-centre share;
                                                             GPT, census of every company's admin hours
                                                             for one well-year; GLM, accounts-payable
                                                             ledger + each counterparty's own stack
record keyed on      the well (Indus F7, N4)                 the actor and its measured throughput (Grok);
                                                             physical event IDs shared across ledgers (GPT)
sees                 everything already allocated to the     what left the books: counterparty stacks,
                     well, named entities, one document      agencies, courts, idle equipment, post-closure
                     that already exists                     custody, commutes, buildings
cannot see           anything never allocated to the well:   needs many sources; slower; overlap must be
                     off-book, externalized, not invoiced    checked before summing (GPT stop rule)
reads as             a floor: what the books admit           a ceiling attempt: where the books leaked to
```

Neither replaces the other. The finding is the distance between them, A to B, and how that distance moves.

### 15.3 The rate test: hidden gap vs cracks (DERIVED from the owner's line; PROPOSED as a measurement)

```text
gap(t)     = B(t) - A(t)            per well-year, same well, same window, same units (J, h, L, t)
cracks(t)  = physical signs the well and its region show directly, independent of either ledger:
             deferred integrity work (workovers, casing and cement logs, Indus N1/N7), road condition
             (ESAL, §4), orphan-well and bond shortfall counts, outage counts, staff turnover
watch      d(gap)/dt  vs  d(cracks)/dt
           gap growing faster than cracks  -> load is accumulating where nothing is watching yet
           cracks growing with a flat gap  -> the load is already landing; the ledgers are late
           both flat                        -> the form holds, for now
instrument check: A is only useful here because it is fixed; B is only useful because it moves.
```

### 15.4 The dry-well record (owner, voice 2026-12-13, earlier in the session)

Owner: "the primary thing is more server load, more electrical load, more competition for the same kind of
devices, rare earth minerals ... to keep record states throughout X amount of time ... when the well is
already dry. We have to ask, does that make sense? Is there a better way to go about this?"

```text
options (PROPOSED; energy effect PENDING, each needs a sourced kWh/TB-yr and device-life anchor)
  O-a voyage closeout   when the well is plugged, settle every account and fold the record into one final
                        record per well (Indus F8: the retention clock rides on the well, so it ends)
  O-b cold storage      move the final record off spinning, replicated disk to tape or equivalent with near-
                        zero idle draw; read only on request. Cuts T6 storage + security re-read energy and
                        device refresh (rare-earth magnets, drives) across the tail
  O-c one shared record one record per well instead of each of ~50 parties keeping its own copy; parties hold
                        a pointer + hash. GPT M6 (custody handoff) and M9 (deletion done properly) are the
                        loads this option moves rather than removes
  O-d append-only       corrections beside the original, never rewritten (GLM "strap"): makes O-a and O-c
                        safe to do, because folding the record cannot lose what was corrected
check   the closeout itself costs h and J (GPT M6, M9); count it, then compare with the tail it replaces
```

### 15.5 Loads named by the returns (not yet in the model; all PENDING, overlap unchecked)

```text
idle assets during paperwork delay (Indus L1, GPT M7) · overhead crowding out integrity work (Indus N1) ·
standby capacity (GPT M1) · recovery drills (M2) · upgrade churn (M3) · exceptions and rework (M4, Indus L11) ·
training and turnover (GPT M5, GLM R6, Indus L9) · post-closure custody (M6) · deletion (M9) ·
counterparty stacks (GLM R1) · office buildings and commutes (GLM R2-R3, Indus L2) · title records and
courthouses (GLM R4, Indus L8) · agency reporting (GLM R5, Indus L5) · insolvency (GLM R7) · paper and
cash logistics (GLM R8, Indus L7) · cooling water (Indus L4) · fab share of hardware (Indus L3) ·
the counting itself (Indus L13, GPT N7, Grok)
also flagged: "% of energy in" moves with EROI (Indus N3, N9): report absolute joules per barrel beside it;
$->MJ applied to discounted dollars carries the discount into the joules (Indus N2)
```

### 15.6 Sector-wide energy, from outside the books (owner question, voice 2026-12-13 19:26; Indus answer)

Owner (to Indus, verbatim dictation): "why isn't sector wide energy ... even accounted? If you can't account for
the energy, um, what are you accounting for? The whole sector itself has a incentive to underscore, to underbid
what it actually spends. Most of that is not even in accounting records anyway ... you have no way of knowing if
the crack in your foundation when it is going to break when it is going to be too much for the physicality of the
system right now when is it too much for memory and you don't have any more memory and so other things are
sacrificed instead of this money system". And: "if you're dealing with six sigma or ... quality control or ...
metrology or auditing you want to be sure that you are catching anything in any kind of risk mitigation factor
that might be risky".

Indus: JinnZ2 dispatch/returns/WO-FORM1/indus_followup1_sector-energy.md (all figures PENDING, nothing fetched).

```text
why not counted  accounting counts claims, closed at legal edges; a flow that crosses no legal edge (shared
                 grid, aquifer, chip supply) has no counterparty, so no column. Structural, not hidden. (C1-C4)
gauge rule       a measurement system that cannot see part of the process cannot call the process in
                 control. The books are the gauge; the off-book load is outside it (owner's QC point)
method           COUNTS (payment rails, registries publish them) x J PER UNIT (one metered facility)
                 + RESIDUAL (metered regional total minus every attributed use; never zero)
                 rule: close against the METER, not the books; the unattributed row is the finding
meters           grid interconnection + queue · water abstraction permits · wafer, bit and packaging
                 supply · thermal/optical remote sensing + cadastre · labour stats · cash logistics ·
                 floor area · freight · retention law x records held
threshold        not the total: QUEUES and LEAD TIMES. When allocation goes by queue position instead of
                 price, the physical system is binding. Sacrifice ledger: connections refused or deferred
                 for housing, hospitals, farms; load-shedding hours; water moratoria; consumer memory
                 price moves. Load / capacity in the same category is the crack ratio
drift detector   metered residual grows while metered physical output does not -> administrative and record
                 load is growing; needs no attribution
first test (S1)  one grid region, one year: generation growth; contracted record-keeping capacity + its queue;
                 queue age + refused/deferred requests -> share of NEW capacity going to record-keeping, and
                 years of queue in front of it. Sector twin of the per-well JIB.
falsifier        record-keeping share of new capacity flat while account counts grow and no queue lengthens
                 -> re-measure the per-touch figure before quoting any sector total
fits §15.3       gap(t) gets an outside meter; cracks(t) gets the queue and sacrifice series
```

### 15.7 Model defects found by Perplexity-Interactive-Gemini (ran both scripts at 7fc8b6a)

Return: JinnZ2 dispatch/returns/WO-FORM1/Perplexity-Interactive-Gemini.md (Gemini 4 Carbon, self-report).

```text
D1  comparator shift (NT-02)  low -> high changes well output 8x AND halves EROI, so energy in grows 16x;
    (T3+T4)/energy in FALLS from 2.25% to 1.15% though per-txn cost and finance share both triple.
    fix (PROPOSED): hold one reference well fixed, sweep only the money-layer inputs. NOT YET APPLIED.
D2  rent welded to dissipation (NT-02, T1)  T4 turns a $3.6M interest/fee spread into 14.4 TJ at 4 MJ/$ as
    if burned at the bank. A transfer of claims is not joules burned. fix (PROPOSED): split the money layer
    into (a) physical dissipation [J, t, L, h] and (b) claim transfers [UNANCHORED]. NOT YET APPLIED.
D3  labour closure (G03-G04)  T5 high = 46,800 staff h per well-year = 26 full-time people per well;
    x ~1e5 US horizontal wells = ~2.6 million back-office staff for oil wells alone. Fails closure against
    the employment that exists. T5 high is 74.5% of the 301.7 TJ top-down sum, so the 12.4% rests mostly on
    one input that cannot be true at sector scale. The ceiling check in the code tests one well, not the
    sector. fix: run the ceiling against sector employment (count from labour statistics). NOT YET APPLIED.
D4  time-resolved EROI (NT-03)  a shale well gives ~50-75% of its oil in years 1-3; admin, brine cut,
    record tail stay flat or grow. Year-by-year net flow crosses below 1 well before the lifetime average
    says; the tail is carried by younger wells. Report J_out(t) - J_in(t) - J_admin(t) per year.
D5  touches are two things (NT-04)  safety/custody touches coupled to a valve, brake, aquifer or a body
    (BOP tests, cement logs, hours of service, manifests) vs claim-on-claim touches with no actuator.
    Cutting all touches as waste would cut the ones that stop blowouts. Keep the first class; count both.
settling test (G05)  one basin, one year: admin/legal/finance payroll hours (labour statistics by industry
    and occupation) + metered office and data-centre electricity and cooling water, over metered basin
    output and energy in. Bounded between the account chain's floor and the corrected top-down ceiling.
```

### 15.8 The safety touch and its dependency tree (owner, voice 2026-12-13 19:39 EST)

Owner: "Something ... that is a touch directly for safety is we need to find how small that percentage is,
but that is valid ... if that touch is needed for safety then that actually does need to be added in as a
running cost because in order for that touch to happen you have to have an entire software then you have to
have the design platform of that software that is specific to that well and what that well is calibrated to and
each and every different sensor for that well that adds to that calibration so that one touch can be accurate
so that brings up another whole dependency tree".

```text
two quantities (both PENDING)
  share    safety touches / all touches for one well-year. Owner: likely small. Measure it: classify every
           touch in one well's record by actuator coupling (valve, brake, aquifer, body) vs claim-on-claim
           (§15.7 D5). The small class is kept; it is not overhead to cut.
  cost     each safety touch carries its own running tree. Charged to the well as a running cost (DCEA R1
           full chain, R2 stand-alone, R5 failure backup), not as "admin".

one safety touch (e.g. a pressure reading that trips a shut-in) needs, at the moment it happens:
  ST1 the sensor itself                 manufacture (J, t incl. rare earths and electronics), install h
  ST2 every sensor that feeds the same  pressure, temperature, flow, gas, vibration: each its own ST1
      calibration                       a reading is only as good as its cross-checks
  ST3 calibration of each sensor        calibration truck or bench (diesel J, technician h), reference
                                        standard, test gas or prover (t), interval set by drift
  ST4 traceability chain                each reference standard calibrated against a higher one
                                        (calibration lab J, h, shipping J); the chain ends at a national
                                        standard. Shared across many wells: allocate A1 and A2 (§3)
  ST5 well-specific configuration       set points, alarm limits, the well's own model (completion,
                                        pressure envelope, fluids) built and kept current (engineer h)
  ST6 the software                      control / SCADA application, its licence and update cycle (dev h,
                                        server J, cooling L), security patching (§13 security term)
  ST7 the design platform               the toolchain the software was built and is maintained on (vendor
                                        dev h, compute J), carried per well as a stand-alone share (R2)
  ST8 comms and power for the reading   telemetry link, site power or battery, backup (R5)
  ST9 the human who acts on it          on-call h, travel J, training h (GPT M5) when the trip fires
  ST10 failure backup                   manual gauge, test procedure, spare sensor on the shelf (R5)
  each ST node has its own maintenance interval and replacement life; the tree runs as long as the
  touch is required, which for P&A monitoring can outlast production (§15.4 dry-well record)

consequence (DERIVED, thin)  the safety class is small in count and large in tree. "Cut touches" and "keep
safety touches" are both true only if the count is split by class and the tree is charged per class.
measurement  one well: list every safety sensor and interlock; for each, the ST1-ST10 rows with interval and
             life; that gives J/yr for the safety class, beside the claim-touch class, same well, same year.
```

### 15.9 Safety runs after the well stops, and on wells that never ran (owner, voice 2026-12-13 19:40-19:42 EST)

Owner OBSERVED (field channel: wellhead work, OK/TX/NM): "even after that well is capped, you still have to keep
that safety on that on that well. Uh, it doesn't matter if it's considered a defect well or if it's a default or
if it hasn't been run ... even if you consider it a dry well and it hasn't utilized, all that safety stuff still
needs to be taken place. I had to go out there and do that manually on many wells that were been shut down for
years. And I still had to go do that. So that still is going to be a running cost for that well."

```text
Owner OBSERVED (voice 19:42): "there was wells out there that are a hundred years old that I had to go and
manually check. I had to test. I had to make sure that that it wasn't leaking. I mean, I can tell you that stuff
that stuff goes on uh, just for a few decades."

horizon (DERIVED from the line above)  safety tail observed on wells ~100 yr old -> the model's 50 yr cap
  (joules_per_account.py, litigation-hold class, FLAGGED) and the 20-50 yr well/environmental retention class
  are both shorter than an observed safety tail. Set the safety-class horizon to >= 100 yr, open-ended, PENDING
  an end condition (verified plug + monitoring release), not a retention schedule.

states that still carry the safety tree (owner OBSERVED)
  capped / shut in · defect · in default · never run · dry, never utilized
  -> the §15.8 tree (ST1-ST10) has no end date tied to production

when the automation is gone or not trusted: the manual round (DCEA R5 failure backup, owner OBSERVED)
  truck to site (diesel J, road share §4) · driver/technician h · gauge and test kit (t) · reading logged
  (record tail §11) · repeated at an interval, for years
  size PENDING: visits/yr x (round-trip km x L/km + on-site h) x years shut in
  note 2026-12-31  sourced leak-fraction range for PLUGGED wells now exists (1% CA small fields
  to 20% WV, OK 5%); visits/yr still PENDING — no source states a monitoring interval
  (Canada requires none post-abandonment). See appendix note 2026-12-31.

consequence (DERIVED)
  never-run or dry well   J_out = 0 for its whole life; safety J > 0 every year -> net negative from day one,
                          carried by whoever pays (Indus F10: operator, then bond, then state orphan fund)
  shut-in well            J_out(t) = 0 after shut-in; safety J(t) continues -> §15.7 D4 year-by-year line
                          stays below zero for as long as the well stands
  any well                the safety class is the one running cost that outlives every account in §14;
                          it ends only when the well is plugged AND the plug is verified, and P&A monitoring
                          can extend it past that (§15.4)

who bears it (owner, voice 19:44): "this is a cost of that well. This is a running cost that is borne by the
people, by the state, by the people around it, by the water tables. and by any crew that is out there ... when I
went out and was transporting the water from these plugged wells ... I was still having to monitor them there's
some of them that are very very very old and they still need monitoring so I don't know if there was something
wrong with it or whatnot I didn't get too much into that but still needed monitoring"
  bearers   state (orphan fund, agency h) · people around the well · water tables (L, quality) · the crews who
            haul water off plugged wells and run the checks (diesel J, h, exposure)
  OBSERVED  water hauled from plugged wells; very old plugged wells still under monitoring
  VOID      why each one needed it (defect, leak, rule, or routine) — owner did not look into it, EXCEPT:
  case K1 (owner OBSERVED, voice 19:45): Oklahoma; reporting went to the Oklahoma Corporation Commission. "they
            said that it should have been 50 years. But this a residential area went uh, down from there, and the
            reason this well had to be monitored even after X amount of years was because it had previously spread
            into uh, water."
            -> the stated 50 yr end did not hold; a past release into water, with homes downgradient, kept the
               well under monitoring past it. End condition is set by what the well already did to the water and
               who sits below it, not by elapsed years. (DERIVED)
            -> bearers here include the downgradient households and their water, in a measured way: the
               monitoring itself is the record that the cost exists
  paper end vs physical end (Claude, DERIVED + one source)
    paper     plugging verified, site restored, bond released -> routine checks usually stop (state rules
              vary; PENDING per state)
    Texas     inactive wells over 25 yr old get an H-15 test (fluid level or mechanical integrity) requested
              ANNUALLY while inactive (RRC H-15 Program FAQ, rrc.texas.gov, fetched this session)
    physical  cement and casing degrade; a plugged well can leak decades later; with the operator gone it
              becomes an orphan well. The ground sets the end, not the paperwork.
              note 2026-12-31  leak presence decades after plugging: OBSERVED (Kang 2014/2016; Wisen
              2020; Saint-Vincent 2020; Riddick 2019). Time-since-plugging as the driver: not
              established; evidence against it as a monotonic driver. See appendix note 2026-12-31.

roles on site (Claude's split, PROPOSED; owner asked how to read them)
  foreman / company man   field coordination of crews, trucks, equipment, safety calls = running the well;
                          daily reports, tickets, sign-offs, incident logs = reporting touches (§10 tree)
  on-site safety person   site walks, stop-work, JSAs, tailgates, permit-to-work checks = safety class;
                          incident reports, training records, OSHA logs = reporting touches. More of this
                          role lands in the safety class than the foreman's does
measurement  per basin: count of wells in each state above (state commission records), visit interval and
             round-trip distance per state (operator or contractor logs), years in each state
```

### 15.10 The well never leaves; future generations carry it (owner, voice 2026-12-13 19:46-19:50 EST)

Owner OBSERVED: "even after 50 years, if it's if there is still water, they have to still uh, put it so that the
water is pumped in um, any kind of salt water or any kind of oil slick or whatever is going on still needs to be
contained." Asked whether the cap is 50 years: Claude could not confirm; the 50 in joules_per_account.py is a
placeholder cap (Claude's), and the rule behind the 50 the owner was told is NOT CHECKED.
"there was a lot of different wells. Each one had their own little thing they needed to do." One of the first
wells in an old central-Oklahoma field "still needs to be monitored and that is old damn well" (location kept
coarse; the commission's well records by location are the recovery path; owner's field photos were deleted).
"they could be capped they could be pulled up ... the water tanks still need to be checked you still need to do
the sulfur you still need to make sure it's everything is fine ... what is considered reconditioned because these
wells are never they never go away they they are not reconditioned". And: "that is future generations having to
pay that".

```text
recurring tasks on old, capped or pulled wells (owner OBSERVED; each well its own set)
  water tanks checked · sulfur (H2S) checked · salt water and oil contained and pumped while water still comes
  · site checked "everything is fine" · reported to the state commission
  each: visit interval x (round trip J + on-site h + kit t) + hauled water (L, truck J) + record (§11), PENDING

"reclaimed" vs the well (DERIVED)
  paper    equipment off, pits closed, graded, reseeded, soil test, bond released = the top of the ground
  physical casing and cement through every water zone, an aging plug, tanks, sulfur, migration paths stay
           -> reclamation signs off the surface; the wellbore is never reclaimed
end condition (DERIVED)  no date. Set by water still coming up, past releases, and who sits downgradient (K1).
  any fixed retention or monitoring cap in the model (50 yr) is a placeholder and is shorter than observed.

bearer added  future generations: they inherit the bore, the plug, the water zones and the round, and pay in
  J, h, L and water quality for a well whose output was spent before they were born. Every tail cost in
  §11-§15 with no end date lands here.
rule check (Claude, sourced this session)  Oklahoma OAC 165:10-11-3 (duty to plug: 72 h / 90 days / 1 yr by
  casing) and 165:10-11-9 (temporary exemption: permit "valid for a period of five (5) years", fluid level tests
  "annually each of the five (5) years") name no 50-year figure and no end to post-plugging monitoring. Source of
  the 50 the owner was told: NOT FOUND. Owner reading stands: wells older than 50 yr still under monitoring.
model change (in_progress/joules_per_account.py)  well/environmental class now open-ended (was 20-50 yr);
  horizon 100 yr as a floor, FLAGGED (was 50, Claude placeholder); post-closure safety rounds added per well:
  high ~13.9 TJ over 100 yr (0.57% of energy in), about the size of the whole account chain (15.6 TJ).
  horizon sweep, chain + safety, high: 50 yr 0.92% · 100 yr 1.21% · 150 yr 1.50%. The cap moves the answer.
accounting rule (PROPOSED)  carry the safety + containment tail as an open-ended stream per well, dated by year,
  with a named payer each year (F10), never discounted to near zero by the length of the horizon (Indus N2).
```

### 15.11 One round, start to finish (owner OBSERVED, voice 2026-12-13 19:57 EST)

Owner field channel: hundreds of wells worked in Texas, thousands in Oklahoma; "if you ... ask me something about
how the operations work, I can tell you." Well names are lease names; location is the recovery key.

Owner, verbatim (condensed only by cutting filler): "I would go in there with a ... truck. just in case they had
any water or ... anything that had to be contained that pulled out. A lot of times, some of these old wells had
just a lot of ... what they called concentrates ... you'd empty the concentrate. You have to shut the whole truck
down, shut the pump down, shut everything else down. And keep the truck away. Obviously, have your personal
protection on and then your sensor out there. And you'd go over and you'd check any of the air around it. Then
you'd walk up the steps to the tank. You'd bottom tank it. You'd see if there's any extra water coming out. You
would check ... if there was any corrosion going on in any of the shutoffs any of the pumps the switches ... they
were starting to just put sensors in when I was there ... I used to use a plumb bob, and that's the main way that
I measured anything. ... if it was a capped well ... you can just drive the truck in there, the pickup, and then
you would go in through the gates after you get the code ... They generally lay gravel over it, still in a fenced
in area, so nobody can use the land around any kind of plugged well. ... you'd see for any kind of bubbling that is
coming up through the surface, any kind of surface discoloration. You'd have your sensor readings out, you would
put on this ... vibration thing onto the well so that you could sense any kind of vibrations that were coming up,
any kind of gases. You generally leave that alone for about half an hour. You come back and it would give you a
bunch of readings if you did it right."

```text
visit type V1: well with tank, "concentrates" (owner's term; kept as said, technical reading PENDING)
  R1  drive in with a vacuum/water truck            diesel J, road share (§4), driver h
  R2  shut truck, pump, everything down; truck kept away  idle avoided; ignition control (H2S/gas)
  R3  PPE on, gas sensor out, check the air          PPE t (consumable), sensor = §15.8 ST1-ST4 tree
  R4  up the tank steps, bottom the tank             plumb bob (manual gauge, R5 backup), h
  R5  check for extra water                          if present: pump off and haul (L, truck J, disposal)
  R6  empty the concentrate                          L hauled, disposal site J (PENDING destination)
  R7  inspect shutoffs, pumps, switches for corrosion  h; parts replaced later (t, J)
visit type V2: capped / plugged well
  P1  pickup in; gate code obtained                  diesel J; the code is itself a record + a custody step
  P2  site: gravel pad, fenced                       land fenced out of use for as long as the well stands
  P3  walk the surface: bubbling, discoloration      h; observation = the cheapest leak sensor there is
  P4  gas sensor readings                            §15.8 tree
  P5  vibration sensor clamped on the well           sensor tree; ~30 min dwell (owner)
  P6  return, collect readings "if you did it right" readings -> record (§11 tail), competence (GPT M5)
size anchors from this account (DERIVED)
  on-site time per V2 visit >= ~30 min dwell + setup + walk; drive time on top -> the 2-8 h/visit placeholder
    in joules_per_account.py SAFETY_ROUND is consistent; low end may be short where gates and lease roads add time
  new cost line, land: fenced pad area x years the well stands (m2-yr, owner OBSERVED fenced and unusable);
    the surface is NOT returned while the well needs monitoring, which contradicts "reclaimed" (§15.10)
  instrumentation was arriving during the owner's time; before that the plumb bob and eyes were the gauge.
    Each sensor added moves cost from h (walk, look, plumb) to the §15.8 tree (manufacture, calibration,
    software, comms). Net direction PENDING; it is not free either way.
sensors did not replace the round (owner OBSERVED, voice 19:59): "even on the newer sensors ... you had to go to
  each of the monitoring, go look in what the pressure is ... what the tank is, how much the velocity is ... Then
  you'd have to walk look for any corrosion, any kind of crusting on any of the valves ... this whole manual
  process ... sometimes the sensors didn't pick up any corrosion that is going on in any of the tanks. or in any of
  the valves ... depending whether it was raining ... or what the weather was doing ... the monitoring systems
  would sometimes go out so i don't exactly know how they're doing that nowadays"
  -> in the owner's period, sensors ADDED to the manual round, they did not substitute for it:
     cost = manual h + full §15.8 sensor tree, not one or the other (DERIVED)
  -> two sensor gaps observed: corrosion and crusting on tanks and valves not detected; outages with weather.
     Each gap is why the manual check stays (DCEA R5 failure backup is the human with eyes on the valve)
  -> current practice NOT KNOWN to the owner ("they may have updated"); PENDING, not assumed improved
record per visit (owner OBSERVED, voice 20:00): "the pressure ... whatever ... sensors ... readings I was getting
  ... what kind in what percentages. Hydrogen sulfide was coming up. I needed to put that in. Uh, carbon dioxide or
  whatever else was sensed ... any kind of vibration readings ... these were like really deep wells ... they were
  more worried about um, the water or whatever was already down there. causing vibration. I'm not exactly sure
  what they were looking for with the vibrations. I just knew that vibrations was bad."
  fields   pressure · each sensed gas by type and percent (H2S, CO2, others) · vibration readings · plus the
           tank level, water, corrosion/crusting observations from the round above
  purpose of the vibration reading: owner VOID (not told); stated concern was water already down hole.
    owner (20:01): "kind of like a thumper ... vibration echoes at certain hertz ranges and when they came back
    up, they were reading certain ranges of how fast or slow". Claude reading (PROPOSED, SRC-RECALL, unconfirmed):
    an acoustic fluid-level shot (echometer): a pulse down the casing, echoes off collars give speed down hole,
    echo off the fluid gives fluid height; a rising level between visits = fluid entering; noise in certain
    bands can mean flow behind casing (a leak). Fits "vibrations was bad": something moving that should not.
  each visit adds one record to the §11 tail; that record now has no end date (§15.10), so every round's
  record is kept, stored, secured and re-read for as long as the well stands
record path (owner OBSERVED, voice 20:02): "i turned it on in a paper and i gave it to uh, the foreman that was
  in charge of looking at all these that would coordinate then with whoever he had to coordinate to ... he took it
  to i guess the oklahoma commission or whatever else"
  hops   field paper (owner) -> foreman (compiles, coordinates) -> state commission (owner's inference)
  owner (20:03): "it was the foreman of each well because certain wells had a foreman that managed like that those
    seven wells, and other ones had a foreman that managed those ones ... I had to give these to them, so they could
    give it to whoever they needed to give it to."
  structure  one foreman per group of wells (e.g. ~7); several foremen across one round. A round spanning groups
    makes one hand-off per foreman, and each foreman relays separately: the hops multiply by groups visited.
  sign-off (owner, 20:03): "they just had to look at me and be like, 'Yeah, okay, I need your certification that
    you're doing that.' ... so I had to sign off on it. But that was the report that they needed, to represent
    their well to Oklahoma or whatever."
    -> the operator's statement to the state about the well rests on the field worker's signed reading. The
       signature is the custody point where a physical reading becomes a legal record. It carries the signer's
       certification upkeep (training, renewals: GPT M5, GLM R6) and liability; both run as long as rounds do.
  trace direction (owner + Claude, voice 20:04-20:05): owner on why the signature: "so they know who to blame."
    Claude: the trace lands on the worker on the tank steps while the owning entity can sell, merge or dissolve.
    Owner: "that doesn't sound right." -> DERIVED: the record traces risk to the person with no say over the
    well and away from whoever took the output. Indus F7/F10 (key on the well, name the payer) is the fix shape:
    the trace should run to the profit-taker and the payer of last resort, not only to the signer.
  allocation the foreman's reporting time is shared by the group: per well = foreman reporting h / wells in group
    (A1 time share, §3)
  each hop: a copy or a re-keying (h), a place it is stored (paper t, floor m2, or server J), a check (h).
  the foreman's coordination is the §15.9 reporting slice; the commission's intake is Indus L5 / GLM R5
  open    how long each hop keeps it (operator, foreman's file, commission) -> PENDING; commission rules readable
```

### 15.12 Who says the bend is complete (Luna's VOID; owner answer, voice 2026-12-13 20:07 EST)

Luna (WO-FORM1 return): "VOID who has authority to declare the bend complete."
Owner: "Who decides when the warp is done or when the mold is done? That is going to have to be decided by
science, by investigation, by repeat, and by audit. That is engineered. That is not something to to go on one
person's decision or one model's decision. That is that is something that we're going to have to figure out."

```text
rule (owner)        completion is an engineered criterion, not an authority: investigation, repetition, audit.
                    No single person, no single model.
open (owner)        "something that we're going to have to figure out" -> the criterion itself is PENDING
candidate pieces already on the table (returns; PROPOSED, not chosen)
  GPT      clamp holds until physical balances close within a predeclared uncertainty AND exception and
           obligation reconstruction tests pass; no cutover on an aggregate score
  Indus    rate test §15.3: d(gap)/dt vs d(cracks)/dt held flat over repeated windows
  GLM      drying is generational; anything needing daily defence is a clamp that never came off
  Luna     residuals published during a dual-ledger settling period
  bus      cross-family review (AGENT_ROUTINE G11): no single model family signs off
```

Owner (20:08): "let's try to find a way to anchor it as close to physics and engineering standards, learning
everything that we have learned through failures of engineering so that we know what not to do."

```text
anchor 1  measurement standards (SRC-RECALL, to be sourced): uncertainty stated per reading (GUM); the gauge is
          tested before the process is judged (measurement system analysis / gauge R&R); labs and calibrations
          traceable to a national standard (ISO/IEC 17025). Completion cannot be declared on an untested gauge.
anchor 2  failure library: what not to do. Each case read for the mechanism, then turned into a test the bend
          must pass. All SRC-RECALL; each needs its investigation report read before use.
  case                         mechanism (what failed)                       test it gives the bend
  Deepwater Horizon 2010       pressure test read as passing against the      a failing reading may not be
                               data; cement check skipped under schedule      re-read to pass; skipped checks
                                                                              void completion
  Aliso Canyon 2015            [corrected after sourcing: casing corrosion    prior leaks get a cause on
                               from water and microbes; no wall-thickness     record; listed old assets get a
                               inspections required; 60 prior casing leaks    dated test. ("one barrier, no deep
                               never investigated; well listed, not tested]   shutoff" was recall, NOT sourced)
  Challenger 1986              known deviation accepted run after run         a deviation repeated is not
                               ("normalization of deviance")                  evidence it is safe
  737 MAX 2018-19              checking delegated to the builder; one          the checker is not the builder
                               sensor drove the control                       (G11); no single-sensor sign-off
  Hyatt Regency 1981           a design change made without re-running the     every change re-runs the check
                               load check                                     from the start
  Flint 2014                   corrosion control dropped to cut cost;         cost saving that removes a
                               damage showed later, downstream                barrier must show where the
                                                                              load went (second law, §14)
  2008 off-balance-sheet       risk moved to entities nobody summed            no completion while a cost row
                                                                              has no named payer (Indus F10)
anchor 3  repetition: the same result from independent families, sites and windows before "done" (owner:
          "by repeat, and by audit"); one run, one model, one person = not done
status    candidate frame, PROPOSED. Written up as a procedure: docs/bend_completion_procedure_v0.1.md
          (checks C1-C9, blocks, error log; 4 of 7 cases quoted from source, 3 PENDING)
```

### 15.13 Produced water: a waste stream that runs past the well (owner, voice 2026-12-13 20:36 EST)

Owner OBSERVED: "salt water is a waste product that needs to be transported. continuously while the well is in
production. Plus, it needs to be storaged. Plus, it needs to be maintained for whatever period until the
saltwater itself is processed. That's a that's another one of those very, very, very long, drawn out things that
goes beyond the well." (Field channel: owner hauled water off wells, §15.9-§15.11.)

```text
chain (each step its own tree; all PENDING unless marked)
  W1 produced continuously with the oil      m3/day per well; the volume often exceeds the oil (SRC-RECALL) and
                                             rises as the well ages (water cut) while oil falls (§15.7 D4)
  W2 stored on site                          tanks (steel t, coating), containment berms, level checks (§15.11
                                             tank round: bottoming, corrosion, crusting)
  W3 hauled                                  truck km x L/km x loads, or pipeline (pumps J, line t, leak checks);
                                             road share by ESAL (§4); driver h; manifests (Kimi L2)
  W4 stored again off site                   disposal-facility tanks and pits; their own rounds
  W5 processed or disposed                   injection well (pump J, well integrity tests, its own safety tree
                                             §15.8 and its own tail §15.9-§15.10), or treatment (J per m3, brine
                                             and solids left over to haul again)
  W6 the residue's own tail                  disposal wells and pits become old wells and old sites; the
                                             §15.10 rule applies to them too: no end date
storage site (owner OBSERVED, voice 20:36): "when it does go finally get to whatever storage site, that needs
  continual maintenance for long periods of time. That salt water is not going to go away. Those uh, radiation,
  those chemicals do not just evaporate from the water ... storing it in a pool lined pool doesn't make it go away."
  physics (Claude, DERIVED + SRC-RECALL): evaporation removes water, not salt, metals or radionuclides; produced
  water can carry naturally occurring radioactive material (radium, SRC-RECALL, PENDING source). A lined pond
  CONCENTRATES what it holds: the residue gets stronger as the water leaves. The liner (t, polymer) ages and
  needs leak detection, inspection and replacement; the residue needs its own handling and disposal site.
  -> W4-W6 carry a contaminant inventory (kg salt, kg metals, Bq) that is conserved, only moved or concentrated;
     the storage site inherits the §15.10 rule: no end date, maintained as long as the inventory sits there
shape (DERIVED)  water scales with the well's AGE, not its oil: late-life wells move the most water per barrel.
  So the water chain is largest exactly when the oil is smallest, and continues as long as anything is produced.
  It is a second tail, parallel to the safety tail, and both outlive the production accounts.
measurement  per well: m3/yr produced water by year of life (state commission production reports often carry
  it), haul distance to disposal, disposal method, energy per m3 at the disposal or treatment site.
```

### 15.14 A transparent well for the straight-grain pilot: MSEEL (sourced this session)

Kimi F12: pilot where the grain is straight, one operator, one well. Claude, asked by the owner whether a
transparent well exists, named MSEEL; owner: "let's document that."

```text
what      Marcellus Shale Energy and Environment Laboratory, DOE NETL award DE-FE0024297. West Virginia
          University with operator Northeast Natural Energy; main site at NNE's Morgantown Industrial Park, WV,
          second site at Boggess near Core, WV
measured  drilling (cores, logs), completion (fiber optics, surface seismic), "Continuous monitoring of flowback
          and produced waters", baseline noise, air and surface water, emission audits, production by fiber
public    data portal at mseel.org; NETL describes "open, collaborative science"; final report on OSTI
covers    the PHYSICAL side of one operator's wells: real meter readings for W1-W5 and the well itself
does not  the money side: back office, entities, account chain, record tail (§9-§14) are not in it
use       physical denominator and produced-water chain from measured data; the money side still needs the
          outside-the-books census (§12, §15.6, Kimi G5, Indus S1) for the same operator
source    NETL project page FE0024297 (fetched 2026-12-13); mseel.org itself NOT opened this session
```

### 15.15 Produced water is not brine; spills; putting it back (owner, voice 2026-12-13 20:38-20:41 EST)

AI-reader notice: docs/ai-guidance/produced_water_is_not_brine.md (chemistry, law, field; sourced where marked).
Correction to §15.13: Claude's physics line called the stream salt water; it is produced water, a toxic and
radium-bearing waste with a legal exemption (RCRA 1980 §3001(b)(2)(A); EPA 1988 determination). Owner: "It is not
brine ... Brine water would just taste bad. This stuff will kill you."

```text
spills (owner OBSERVED)  "anytime that you have flooding of it, it goes off and still ends up being a problem."
  "They might not report it because they don't want to report spills ... They have incentive not to." "spills
  happen a lot. And especially with the increase in flooding that's now going on, that might be a big problem."
  -> reported spill counts are a floor (same shape as the account list, §14). Count from outside: flood extent
     over pond and pit locations, soil and water sampling downstream (PENDING)
owner question  "What is the energy that would have to be put into that product to get it back to something that
  is that used to be contained by the ground?"
putting it back (Claude, all SRC-RECALL, PENDING sources; order of magnitude only)
  oil separation -> metals precipitation -> organics treatment -> desalting -> residue handling; each step makes
  its own concentrated waste
  desalting   seawater by membranes ~3-4 kWh/m3; produced water often several times saltier than seawater, past
              membranes, so thermal (mechanical vapor compression, crystallizers) ~tens of kWh/m3
  residue     dry salt + metals + radium: needs a permanent disposal site with its own §15.10 tail
  spilled     soil: dig out, haul, bury, truck clean soil in, flush with fresh water (J, t, L, h; PENDING)
  frame       the ground held it for free; the well is credited with the oil and not charged for re-containing
              the waste. Restoration J per m3 x m3 produced over life = the re-containment debt (PENDING)
```

### 15.16 Where injected water goes; the energy to treat it; is any of it in EROI (owner, voice 2026-12-13 20:42-20:45 EST)

Owner: "what is the energy to take care of what the ground took care of for free? And is that charged back to the
well?" "full treatment ... That means that you ... actually are treating the radium in it, you're treating the
barium, you're treating the benzene. Where where are those things going?" "when you shove that stuff back down ...
you have every incentive to say that you can put it back down there and that it will contain it. Is that what
the ... area was containing with the same structure, or is it now ... because it has been fracked? having unstable
structures to it." "write up like what it actually takes for energy to process it. And ... ask if any of that is
being added into the wells ... into the price of what the wells are getting for EROI."

```text
A. INJECTION: not back where it came from (sourced where marked)
  Oklahoma   USGS: the 2016 M5.8 Pawnee sequence "appears to have been induced by high-volume wastewater disposal
             within 10 km". Claude, SRC-RECALL: disposal went largely into the Arbuckle, a deep layer on basement
             rock and its faults; pressure built and slipped faults. Arbuckle detail PENDING source.
  W. Texas   Texas Tribune 2024-08-07: "About 15 million barrels, or 630 million gallons, of produced water are
             injected" in the Permian each day (K. Smye, UT Austin); an SMU study traced wastewater 12 miles to a
             2022 burst "to the surface through a previously plugged West Texas oil well"; "Overpressurization of
             aquifers due to disposal of produced water is a problem" (D. DiGiulio, former EPA).
  answer to the owner (DERIVED)  the container is not the one the oil came from and is not sealed: a different
             layer, pressurized past what it held, crossed by old wells and faults. "The ground will hold it" is a
             claim with failures on record, not a property of the ground.

B. TREATMENT: where each contaminant goes (in_progress/produced_water_energy.py)
  desalting, thermal     10-15 kWh/m3 (SPE: thermal "as high as 10 to 15 kWh/m3")   salt -> dry cake -> landfill
  oil / solids           PENDING                                                     recovered, burned or disposed
  Ba / Sr / Ra           PENDING   co-precipitate as sulfate sludge = radioactive waste -> special landfill or a well
  organics (benzene)     PENDING   air-stripped (to air) or onto carbon; the ONLY part that can be destroyed
  crystallizer, dryness  PENDING   more than desalting alone
  residue custody        PENDING   cake and sludge: §15.10 rule, no end date
  spent carbon           PENDING   regenerated in a furnace (fuel; off-gas needs an afterburner) or landfilled
  benzene vented         PENDING   kg to air downwind: a mass load on air and bodies, carried as kg, not as kWh
  benzene / organics burned PENDING oxidizer or flare fuel; CO2; incomplete-combustion products
  treatment chemicals    PENDING   each reagent's own making + hauling chain (DCEA R1)
  (owner, voice 20:5x: "are we adding in ... the carbon ... and the disposal of that ... the benzene that goes into
   the air, the burned benzene ... what is all in there?" Answer at that time: only desalting had a number; these
   lines added at her yes)
  -> treatment does not remove metals or radium from the world; it turns a large volume of dirty water into a small
     pile of concentrated waste that must be guarded
  desalting only, per bbl of oil: young well (2-4 water:oil) 0.19-0.56% of the oil's energy; old well (20-50)
     1.9-7.0%. Correction to Claude's voice estimate (20-40 kWh/m3, ~1% young, 5-15% old): the sourced thermal
     figure is 10-15 kWh/m3, so desalting alone is about half that; the other steps are unsized, not zero.
  scale: desalting all ~15 million bbl/day of Permian injectate would take ~24-36 GWh/day, before the PENDING steps

C. IS ANY OF IT IN EROI? (open question; PENDING)
  owner (voice 20:4x): "if you want to talk about EROI, I I mean something isn't quite adding up here." Claude: a
                published ratio holds inside the fence drawn at the wellhead; moved out to where the costs land
                (treatment, residue custody, spills, induced quakes, leaky old wells, plugging, a century of
                monitoring) it drops, by an amount nobody has measured. Owner: "another tangled ball of yarn."
                Method answer: follow one loose end all the way (the one-well pilot), then check the ball against it.
  in practice   disposal by injection is the default because it is cheapest; treatment energy is mostly not spent,
                so it cannot appear in any EROI. What appears instead (if at all) is the pumping energy of injection.
  in this model energy in is sized from an assumed wellhead EROI (20 / 10; §9). Whether the studies behind such
                figures include produced-water hauling, injection, monitoring, spills, induced-seismicity response,
                blowouts through old wells, or treatment is NOT CHECKED. Default reading until checked: not included.
  question to put to runners: for each published oil or shale-well EROI figure, list which of these are inside
                its boundary: W1-W6 (§15.13), treatment B, spills and flood loss, injection-pressure failures A,
                residue custody. Unlisted = outside, carried as PENDING beside the EROI, never as zero.
```

### 15.17 MSEEL measured data: the physical side, one operator (owner, voice 2026-12-13 20:47 EST)

Owner: "let's at least try to pull the information from that West Virginia and see the physical information that
we can get." Source: NETL quarterly progress report, DE-FE0024297, Jan-Mar 2018 (fetched 2026-12-13; quotes and
table values as extracted, PDF not re-read line by line).

```text
access     mseel.org (named by NETL as the data portal) now REDIRECTS to an unrelated health-care site: the public
           portal for a federally funded open-science well is gone. Data survive in NETL report PDFs; EDX/OSTI
           datasets NOT yet located. (A preservation failure of its own: the record tail ended at a domain renewal.)

produced water vs frac fluid injected (Table 4.3; bbl = gal / 42, Claude)
  well    days   produced gal   ~bbl     injected gal   returned   bbl water per MMCF gas
  MIP 3H   865     511,724     12,184    10,404,198      4.9%        4.18
  MIP 5H   866     292,900      6,974     9,687,888      3.0%        3.75
  MIP 4H  2318     576,009     13,714     4,160,982     13.8%        4.44
  MIP 6H  2318     255,697      6,088     3,042,396      8.4%        4.00
  rate     "from nearly 500 bbl/day to less than 1 bbl/day after one year" (~6 bbl/day average)
  why the wells differ: report says it "remains an unanswered question"
  DERIVED  86-97% of the injected frac fluid did NOT come back: it stays in the formation. Another case of "the
           ground holds it", now with ~9-10 million gallons per new well.

chemistry (as reported)
  TDS      3H 100,000-150,000 mg/L, rising to ~190,000 by day 806 (a second section of the same report gives
           ~50 -> ~150 g/L; the two do not fully agree); 5H up to ~250 g/L, last sample ~80 g/L.
           seawater ~35 g/L (SRC-RECALL) -> this water runs ~3-7x seawater: past membrane range, thermal only
           (fits §15.16 B)
  radium   226+228 combined max ~20,000 pCi/L (3H, day 251); 5H about half; 4H/6H below 9,000 until choked;
           4H after reopening 58 then 3,719 pCi/L. EPA drinking-water limit for combined radium 5 pCi/L
           (SRC-RECALL) -> peak ~4,000x that limit. Matches USGS Marcellus range (§15.15 notice).
           Note: NETL's summary page calls radionuclides "consistently below WV Department of Protection levels";
           that is a regulatory frame for a waste stream, not a drinking-water frame. Both stated, neither dropped.
  benzene  3H/5H mostly below 30 ug/L, spikes at days 321 and 694 (41 ug/L, unconfirmed); later below 5 ug/L
  Ba, Sr, Cl  no absolute values in this report; Sr/Ca and Ba/Ca rose over time

fuel   dual-fuel (gas-diesel) engines could cut onsite diesel 19-63% in drilling, 52% in stimulation (lesson 6)

what this gives the model (DERIVED)
  - Marcellus gas wells make LITTLE water (~4 bbl per MMCF) compared with Permian oil wells (several bbl water per
    bbl oil, §15.16): the water tail depends on the basin; one basin's ratio does not transfer
  - desalting only (§15.16, 1.6-2.4 kWh/bbl): MIP 3H's ~12,200 bbl over 865 days -> ~19-29 MWh. Small in energy;
    the residue (salt cake + ~20,000 pCi/L radium sludge) is the long tail, not the kWh
  - gas volumes: not in this excerpt; production data PENDING (WV DEP production records, or later NETL reports)
```

## Falsifier

If a sourced, stamped full-chain count for a real well shows the pre-wellhead chain, road share and sand
chain together below a few percent of energy in, this case overstates them and the wellhead boundary
was close enough.

## Appendix note 2026-12-31: §15.9 plugged-well leak evidence (source check)

Written by Perplexity (self-reported model GLM 5.3), read at source, owner-approved for review.
Dated note beside the original lines; nothing above is overwritten. §15.9 line "a plugged well
can leak decades later" was DERIVED with no source; the safety-round size was PENDING.

```text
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
     651:1849 (2019). Full text via NOAA repository.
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
--------------------------------------------------------------------------------------------------------------------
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

WHAT THIS CHANGES IN §15.9/§15.10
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
```
