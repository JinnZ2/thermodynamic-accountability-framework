# Denominator Root Trace (DRT) v0.1

Co-authored. CC0. Status: PROPOSED. Code: `core/denominator_trace.py` (stdlib, Python 3.9+, selftest 19/19).

Tags: OBSERVED = field report. DERIVED = literature or calculation. PROPOSED = design choice.

## 1. Purpose

DCEA v0.1 §7 lists as open: "Common-denominator method for cross-segment reconciliation (R4): energy units first." DRT is a proposed method for that item. It does not change `docs/DCEA_v0.1.md`, which stays as delivered and sha256-pinned, and it does not change `core/dcea.py`.

The direction comes from the user (2026-11-29). Every denominator should trace down to its root, the way a root-cause analysis does. Many denominators claim to trace something but are mixed, and never reach what they are supposed to measure. DRT finds the chain and shows where it breaks.

## 2. Two roots (PROPOSED)

- **ENERGY.** Physical quantities and money trace to energy (J, MJ) under DCEA's rules: R1 fixed boundary, R3 stamp, R11 PENDING, R13 dated money-to-energy rate. Every energy root also states its basis (site boundary, full dependency chain, metered electricity, primary energy, and so on). Two roots in the same unit on different bases are not the same root.
- **MEASUREMENT.** Counts (people, traits, trials) are grounded, as in any other science, in the measurement people actually put the effort into, within the scope they studied. The root records the measurand, instrument, scope (population, place, window, selection), effort (n, duration, coverage), who measured, the source, and the aggregation level (a single value or a mean over k items).
  - Inside its studied scope a count links straight to its root.
  - Outside that scope it needs a declared transfer link graded ASSUMED, PROJECTED, SUPPOSED, HYPOTHESIZED or INFORMAL, never MEASURED.
  - A missing transfer link is flagged `UNDECLARED_TRANSFER`.

A chain can also stop at a stamped **BOUNDARY** with a reason (DCEA R1). It is **BREAK** when no root is reached, and **CIRCULAR** when a unit reappears in its own chain, for example a dollar defined through an index that is priced in dollars.

## 3. Grades (PROPOSED)

Each link carries a grade and a stamp. A link without a stamp is flagged.

| tier | grades |
|---|---|
| MEASURED | MEASURED |
| DERIVED | DERIVED (computed from measured values or from a definition) |
| NOT_MEASURED | ASSUMED, PROJECTED, SUPPOSED, HYPOTHESIZED, INFORMAL |
| PENDING | PENDING; also any BREAK or CIRCULAR chain |

- **The chain's tier is its weakest link,** by the law of the minimum, as in DCEA's homeostasis rule.
- **Inside NOT_MEASURED the grades are reported as a set and not ranked.** v0.1 does not claim that ASSUMED is stronger than PROJECTED. That order is left open.
- **A conversion factor that is PENDING keeps the chain's value at `None`, never 0.**

### 3b. Read depth (added 2026-11-29, PROPOSED)

A `MeasurementRoot` records how deeply its source was read (`read_depth`, default UNRECORDED) and, for VERBATIM, the `quote` with its locator. The rule comes from a pre-registered audit that re-read 55 claims verbatim (`docs/audits_2026_11/read_depth/`).

| read_depth | effect in `trace()` | evidence |
|---|---|---|
| SNIPPET, ABSTRACT | MEASURED is lowered to DERIVED; flag `READ_DEPTH_CAP:<depth>` | 1 of 23 blind claims changed at the mixed snippet-or-abstract depth (Wilson 95%: 0.8–21%). SNIPPET is capped by judgment call J1 in RESULTS.md. |
| EXTRACTED | flag `READ_DEPTH_BELOW_VERBATIM:EXTRACTED`, no cap | 0 of 20 changed (upper bound 16.1%). One EXTRACTED-depth correction in the pilot was itself wrong (C27). |
| UNRECORDED | flag `READ_DEPTH_BELOW_VERBATIM:UNRECORDED`, no cap | 0 of 3 |
| VERBATIM | no flag, if `quote` is set; otherwise `VERBATIM_WITHOUT_QUOTE` and treated as UNRECORDED | — |
| CONSTRUCTED | exempt | nothing was read |

A cap lowers the grade. It does not say the claim is wrong. It says the claim has not been checked against the passage.

## 4. Mixed and commensurable (PROPOSED)

- **`audit(denominator)`** traces each component and returns one of:
  - `MIXED`, if the parts differ in root kind, energy unit or basis, measurement scope, measurand, aggregation, or grade tier;
  - `UNTRACED`, if a lone chain does not reach a root;
  - `SINGLE_ROOT` otherwise.

  It also reports the weakest tier, the PENDING count and the untraced components.
- **`compare(a, b)`** checks two denominators that share a label. It returns `COMMENSURABLE` only when every root and tier matches. This is DCEA R4: segments are reconciled only through a stated common denominator, never by sharing a label.

## 5. Fixtures (selftest)

Structures are carried from the cited files. The numbers are carried or constructed; none is a new measurement.

| id | case | carried from | result |
|---|---|---|---|
| F1 | productivity, $ / paid hour | `metabolic-accounting/term_audit/audits/productivity.py` @ `e1f00f7` (the hours denominator excludes commute, setup and sleep recovery) | MIXED; paid hours MEASURED, 3 components PENDING; reading paid hours as "all labor" is flagged UNDECLARED_TRANSFER |
| F2 | site vs full-chain EROI | DCEA §4 | NOT_COMMENSURABLE: same MJ, different basis; full chain carries a PENDING trucking node |
| F3 | per enrolled vs per survivor | `study-aperture/experimental/playground/audits/denominator-README.md` @ `7ba3290` (constructed 2/4 vs 2/2) | NOT_COMMENSURABLE: scope.population differs |
| F4 | No Disassemble 0.557 vs 0.551 | `menelly/llm-emotion` @ `5ab9e2a`, `papers/No Disassemble_ Self-Threat Recognition in Large Language Models v1.md` line 280 | NOT_COMMENSURABLE: single prompt vs category mean |
| F5 | control: metered kWh → MJ | 1 kWh = 3.6 MJ by definition | SINGLE_ROOT, DERIVED, no flags, commensurable with itself |
| X | money to energy; a self-defining dollar | DCEA R13 | factor PENDING (no R13 rate is set yet); CIRCULAR → UNTRACED |

Run: `python core/denominator_trace.py` (selftest and reports) or `--report`.

## 6. What this does not do

- It does not set R13's money-to-energy rate. Until one is set, every money chain stays PENDING.
- It does not judge whether a measurement root was a good study. It records the study's scope and effort so they can be read. Validity stays with the source and with Study Aperture's cards.
- The mixed check compares recorded fields. Two roots described with different words for the same thing will show as different. That is a known false-positive mode: normalize vocabulary at entry, not inside the check.
- None of the fixtures is a finding about the cited works beyond the structure carried from them.

## 7. Open

- Ranking inside NOT_MEASURED, if one is wanted, and on what evidence.
- Whether the effort behind a measurement root should itself be energy-accounted later. v0.1 does not do this.
- An R13 rate, and the "differential-glyph method" DCEA §7 names, are not written yet.
- A link from Study Aperture's continuation contract (A01, "denominator sensor") to this file is proposed as a dated amendment there.
