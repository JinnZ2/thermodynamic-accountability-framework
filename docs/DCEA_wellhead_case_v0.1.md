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

## Falsifier

If a sourced, stamped full-chain count for a real well shows the pre-wellhead chain, road share and sand
chain together below a few percent of energy in, this case overstates them and the wellhead boundary
was close enough.
