# Rosetta link

**PROPOSED**, 2026-12-29. Written by Claude for the owner. No second model family has reviewed it.
Read at: this repo [`a434d14`](https://github.com/JinnZ2/thermodynamic-accountability-framework/commit/a434d1452e5501cbaee345cc25992ed1939dbe27), Rosetta-Shape-Core [`8306c18`](https://github.com/JinnZ2/Rosetta-Shape-Core/commit/8306c186277cc5a122bd1e5f2fe0946ccd21cd27).

[Rosetta-Shape-Core](https://github.com/JinnZ2/Rosetta-Shape-Core) already points to this repo. This page is the link back.

Rosetta-Shape-Core is the system of relations itself. [Geometric-to-Binary-Computational-Bridge](https://github.com/JinnZ2/Geometric-to-Binary-Computational-Bridge) explains how to run it with feedback and control. A shape there is what comes out of the relations. It is not a fixed box to sort things into, and the number of corners is not set in advance. (The owner's framing, 2026-12-29, recorded in Rosetta's [draft pull request 61](https://github.com/JinnZ2/Rosetta-Shape-Core/pull/61), not merged when this was written.)

## How the two connect

Both follow energy and ask where it goes when the books do not balance. This repo does it for people, machines and organisations: load in, load carried, load hidden. Rosetta's written rules for joining two relations name this repo's axioms as ground that the join may not break (`bridges/thermodynamic-validation-bridge.json`).

This is a coupling, not an arrow: a change on either side should be readable on the other.

| what they share | here | in Rosetta | carried by code today? |
|---|---|---|---|
| the five axioms | `AI_ENTRY.md` | `bridges/taf-wiring-bridge.json` and a copy in `atlas/remote/taf/` | one way, by copied file. OBSERVED |
| load and fatigue | `core/fatigue_model.py`, `core/human_system_collapse_model.py` | the same load formula and the same three thresholds (1.2, 1.4 and 1.6 times energy input) in `bridges/taf-wiring-bridge.json` | one way, by copied file. Values match. OBSERVED |
| relations of the same kind in other systems | would show whether a load pattern found in people also holds in a river or a machine | the equation families | no. PROPOSED |

## EXPLANATION GAP?

Rosetta's bridge gives each axiom one shape and reads fatigue as a path of steps, one state after the next. Later work here describes a slope across a whole field: each position has its own cost and its own return, and a cost pushed off one position lands on another.

PROPOSED reading: the idea is larger than either file shows. These are traces already in this repo, quoted as they stand and not filled in:

| where | commit | the words |
|---|---|---|
| `README.md:6` | [`d5e6b1c8`](https://github.com/JinnZ2/thermodynamic-accountability-framework/commit/d5e6b1c8), 2026-11-03 | `Physics-first accounting of where energy actually goes in institutions, labor and markets.` |
| `docs/position_gradient_v0.1.md:11` | [`d8fcf622`](https://github.com/JinnZ2/thermodynamic-accountability-framework/commit/d8fcf622), 2026-11-29 | `Money is a gradient across people.` |
| `core/integrations/mandala_fieldlink.py:46` | [`b8b3355b`](https://github.com/JinnZ2/thermodynamic-accountability-framework/commit/b8b3355b), 2026-04-25 | `Rosetta-Shape-Core, Geometric-to-Binary, Fractal-Compass-Atlas,` |

## What does not line up today

- `docs/position_gradient_v0.1.md` is from November 2026. Rosetta's copy is from March 2026, so it cannot hold it. OBSERVED.
- `core/integrations/mandala_fieldlink.py` names Rosetta as a sister repo. It does not call it. OBSERVED.

Nothing above was corrected in either repo.

## Open (VOID)

- The gradient written so that Rosetta's records could hold it. They have no field for position.
- Recovery: how load goes back down, and how fast. Not in Rosetta's copy.
- Whether the connection stated here holds. That is for a reviewer from another model family, and then the owner.

No `.fieldlink.json` was changed or added. Rosetta's own count of one-way links reads those files, so it will still list this repo until one is.
