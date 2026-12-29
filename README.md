> Read first: [READING_PROTOCOL.md](READING_PROTOCOL.md) (how to read this repo).
> Map, not prescription. Errors are data. Check it. Built for the need, revisable.

# Thermodynamic Accountability Framework

Physics-first accounting of where energy actually goes in institutions, labor and markets.
Unit: joules. Culture is overlay; physics is foundation. CC0.

## Start here
| Reader | First file |
|---|---|
| AI system | AI_ENTRY.md |
| Physics | core/fatigue_model.py |
| Auditing an institution | calibration/README.md |
| New domain | calibration/RELATIONSHIP.md |
| All reading paths | CLAUDE.md |
| Symbols, equations | docs/glossary.md |

## Denominator accounting (DCEA)
Rules: stamp every number · unknown = PENDING, never 0 · price where people actually
buy · homeostasis scored by minimum need · transfers charged back.
| File | Content |
|---|---|
| docs/DCEA_v0.1.md | 13 rules |
| docs/worker_side_ledger_road_driver.md | cost of access to work, road driver |
| docs/DCEA_checks.md | recomputed figures, open items |
| core/dcea.py | calculator |
| docs/denominator_trace_v0.1.md, core/denominator_trace.py | Denominator Root Trace: every denominator traced to an energy or measurement root; mixed denominators flagged; measurement roots carry a read depth, and snippet- or abstract-depth roots are capped at DERIVED (PROPOSED, for DCEA §7 open R4 item) |
| docs/audits_2026_11/read_depth/ | Pre-registered read-depth audit: 55 claims re-read verbatim; 1 of 50 blind claims changed (C14 scope); one earlier correction reversed (C27); sets the DRT read_depth rule |
| docs/position_gradient_v0.1.md, core/position_gradient.py | Position-gradient money/energy ledger: rate depends on position; loss hazards and half-life of effort; externalized cost conserved to a named bearer or UNLOCATED; single national rate flagged unless gradient measured zero (PROPOSED) |
| docs/position_reasoning_v0.1.md, core/position_reasoning.py, tools/reasoning_trace_check.py | Position reasoning trace: no money->energy conversion without declared position; logged inference hops; data coverage gaps as terms; spread required with averages; birth class traced through generations; text checker for model answers (PROPOSED) |

## Directories
| Path | Holds |
|---|---|
| alignment_audit/ | contradictions and obsolescence in AI alignment advice |
| assembly_instrument/ | cross-domain assembly instrument keyed on function; field feedback ledger |
| calibration/ | general audit machinery: fragility, cognition mismatch, provenance |
| community_black_start/ | community-first black-start dependency chain; coordination and defenses |
| concerns/ | cascade and externality audits |
| core/ | fatigue, collapse, energy debt, price guard, scope audits, DCEA |
| core/integrations/ | bridges to sibling repos |
| docs/ | theory, governance, economics, AI guidance, case studies, DCEA |
| game_theory/ | proof pipelines and rational-actor audits |
| gradient_field/ | interacting training gradients (models and humans), interactions, matrix |
| in_progress/ | drafts and notes |
| investment_distribution/ | capital holdings vs regeneration cost |
| judgment_registry/ | version control for stated judgments; integrity flags only, no rating |
| knowledge/ | study scope mapping, edge cases, silence patterns |
| labor_thermodynamics/ | workforce measurement failures, driver-hours register |
| metrology/ | measurement x framework audit, Earth-systems weather |
| misuse_guard/ | checks for the misuse register: local-data loader, fixture pattern scan |
| money_distribution/ | per-receiver split of the Money Equation |
| political_audit/ | institutional, standardization, forecast audits |
| schemas/ | upstream contract mirrors, eval fixtures |
| seeam/ | "people are our greatest asset" as a physical claim |
| signal_calibration/ | preregistered test battery for edge-signal handling in models |
| simulations/ | coupled-system and resilience sims, figures |
| tools/ | repo hygiene: chat-paste check, repo guard |
| visualizations/ | React and HTML views |
| weight_edit_ledger/ | record keeping for weight edits: hash chain, second-reader audit, deploy gate |
| .github/workflows/ | chat-paste check, upstream staleness |
| AI_ENTRY.md | AI onboarding: equations, sims, safe rules |
| CLAUDE.md | full tree, equations, audit notes |
| Field_Guide.md | misuse patterns of substrate-primary frameworks |
| scientific-method-principles.md | epistemic gradient: hypothesis -> law |
| logical-gradient.md | logical gradient: claim -> axiom |
| narrative-distortion-map.md | institutional redefinitions of rigor |
| resilience_stack.py | 3-layer resilience stack |
| support_cartography.py | informal support networks |
| LICENSE | CC0 1.0 |
| docs/readme_archive/ | previous READMEs, verbatim |

## Conventions
OBSERVED / DERIVED / PROPOSED · trailing * = thin volume · scope stamp = date, place,
rules, source · failures are high-yield outputs
([CALIBRATION_AS_PERFECTION.md](https://github.com/JinnZ2/JinnZ2/blob/main/CALIBRATION_AS_PERFECTION.md))

## Run
| Item | Value |
|---|---|
| Python | 3.10+ (3.9+ for most files) |
| stdlib only | everything not listed in the two rows below |
| needs numpy | core/atbs/functional_detector.py, metrology/*_metrology_demo.py, metrology/orbital_octa_v2.py, docs/economics/dynamic_cpi_r/ |
| needs numpy + matplotlib | simulations/ (lhri_sim.py: networkx) |
| DCEA selftest | `python core/dcea.py` |
| DCEA ledger recompute | `python core/dcea.py --ledger` |
| calibration tests | `python calibration/test_calibration.py` |


## Link back to Rosetta-Shape-Core

[How this repo connects to Rosetta-Shape-Core](ROSETTA_LINK.md). PROPOSED, 2026-12-29.

<!-- independent-audit-project-v0.1 -->
## Independent audit project

Note 2026-12-01: This repository is linked to the [Independent Code Audit, Anchor Resilience and Historical Precedence Protocol v0.1](https://github.com/JinnZ2/JinnZ2/blob/main/AUDIT_PROTOCOL.md) — **PROPOSED**. See the [oldest-first progress list](https://github.com/JinnZ2/JinnZ2/blob/main/audit/REPOSITORY_STATUS.md) and [this repository’s current state](audit/PROJECT_STATUS.json). Publication is not audit completion or independent verification; original artifacts and registered baseline history remain intact.
<!-- /independent-audit-project-v0.1 -->
