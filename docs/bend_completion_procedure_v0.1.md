# Bend completion procedure v0.1 (PROPOSED)

written by: Claude (claude-opus-5-5, self-report) · 2026-12-13 · co-authored (JinnZ2 + Claude)
parent: docs/DCEA_wellhead_case_v0.1.md §15.12 (who says the bend is complete)
status: PROPOSED. Steps are a frame to test, not a rule in force.

Owner, voice 2026-12-13:
- 20:07 "That is going to have to be decided by science, by investigation, by repeat, and by audit. That is
  engineered. That is not something to to go on one person's decision or one model's decision."
- 20:08 "anchor it as close to physics and engineering standards, learning everything that we have learned
  through failures of engineering so that we know what not to do."
- 20:09 "this is how we figure out what is going on, uh, where we fail to find fail to find a way of going on,
  or where we get things wrong. I'm willing to be wrong."

## 1. What "complete" means here

```text
the bend    a rigid system (ledger, rule, institution) moved onto the form (physical-flow record) without
            losing the knowledge in it (WO-FORM1)
complete    every check in §3 passes, on repeated independent runs, with nothing in §4 open
not a vote  no single person, no single model family, no aggregate score declares it
reversible  "complete" is a status with a date; a later failed check reopens it (§5)
```

## 2. Inputs every check needs

```text
I1  the gauge         which instrument produced each reading, its stated uncertainty, its calibration chain
I2  the boundary      what is inside the count and what is not, named before the first reading
I3  the payer         for every cost row, who pays each year, including after the entity is gone
I4  the record        originals kept unedited; corrections beside them, dated (append-only, GLM "strap")
I5  the runs          who ran each check: model family, person, site, window
```

## 3. The checks (each from a failure; source status in §6)

```text
C1  NO RE-READING A FAIL TO PASS
    from: Macondo/Deepwater Horizon. Work went ahead "despite a failure to demonstrate the integrity of the
    cement job even after multiple negative pressure tests"; a bleed-off that would likely have shown the leak
    was not attempted.
    test: a check that failed stays failed until a NEW measurement passes it. Re-interpretation of the same
    data does not clear it. Log every attempt.

C2  NO SKIPPED CHECK
    from: Macondo. "No cement bond log was run to investigate the condition of the cement."
    test: every check named in the plan has a result. A skipped check = VOID, and VOID blocks completion.

C3  OLD LEAKS GET INVESTIGATED, OLD ASSETS GET TESTED
    from: Aliso Canyon. Casing "ruptured due to corrosion from water and microbes"; rules "failed to require
    inspections of the thickness of casing walls"; "60 casing leaks before the incident" with causes never
    investigated; the failed well was on a 1988 list of old wells but "not among the seven tested".
    test: every prior failure in the asset's history has a cause on record; every asset on a watch list has a
    dated test result, not only a place on the list. (Ties to §15.9-§15.11: rounds on old wells.)

C4  A REPEATED DEVIATION IS NOT EVIDENCE OF SAFETY
    from: Challenger. Erosion was seen, fixes seemed to work, flights returned, and the problem came to be
    treated as acceptable risk ("normalization of deviance").
    test: any reading outside its expected band, seen more than once, is tracked as an open finding with a
    cause, not absorbed into the baseline.

C5  THE CHECKER IS NOT THE BUILDER; NO SINGLE-SENSOR SIGN-OFF
    from: 737 MAX. "faulty data from a single angle-of-attack sensor caused MCAS" to force repeated nosedives;
    the House report found undue pressure on company employees acting as FAA representatives.
    test: the party that built the bend does not certify it (bus rule G11: a different model family reviews).
    No completion rests on one instrument, one reader or one model.

C6  EVERY CHANGE RE-RUNS THE CHECK FROM THE START, AND THE ORIGINAL GETS CHECKED TOO
    from: Hyatt Regency. A rod change "essentially doubled the load on the box beam-hanger rod connections";
    load at collapse was "only 31 percent" of code capacity; the original detail would have been about 60
    percent and "would not have satisfied the Kansas City Building Code".
    test: a change to the form or the inputs re-runs all checks, not only the changed part; the unchanged
    original is not assumed sound.

C7  A SAVING THAT REMOVES A BARRIER MUST SHOW WHERE THE LOAD WENT
    from: Flint. The state told plant staff "corrosion control treatment was not required"; "the corrosiveness
    of the drinking water leached lead from pipes and plumbing fixtures".
    test: any step that cuts cost by removing a protection names the downstream bearer and the measured
    effect there (second law, wellhead doc §14). No name, no measurement = not complete.

C8  NO COST ROW WITHOUT A PAYER
    from: 2008 (structural: risk moved to entities nobody summed; owner, wellhead doc §14). Source status
    SRC-RECALL: FCIC conclusions not retrieved this session.
    test: every row in the count has a payer for every year it runs (I3). An unpaid row blocks completion.

C9  REPEAT
    from: owner rule ("by repeat, and by audit").
    test: C1-C8 and C10 pass on at least two independent runs: different model families, and where physical,
    different sites or windows. Number of runs required: PENDING (owner: "we're going to have to figure out").
```

C10 NOTHING IS CUT UNTIL WHAT IT SUPPORTS IS MAPPED (owner approved, voice 2026-12-13 20:20)
    from: owner, voice 20:12-20:16. "there's going to be a time where memory or where storage or where amount of
    storage needs to be become an issue ... external circumstances, cyber threat, whatever it is." "choices will
    be made on whatever can be ... not seen on the books. that can be cut. And if you don't know what that is
    supporting or not supporting, or whether it's doing multiple jobs, then whatever is cut is not seen. And ...
    if it's not seen, then the cracks that will form from there will not actually be able to be structurally um,
    even known to be a problem." "it would be mostly considered like a black swan event." "it's such a repeat
    event of a pattern that it's it's pretty predictable."
    test: before any record, touch, process, storage or compute is cut, every job it does is listed, seen or
    unseen, with what depends on it. An unmapped item may not be cut; "looks unused" is not a map. Upstream of
    C7: C7 asks where the load went after a cut, C10 asks what was holding before it.
    scarcity order (DERIVED from §15.7 D5, §15.8): under a storage or power squeeze, safety and actuator-coupled
    records are mapped and kept first; claim-on-claim records are the first candidates to compress or shed, and
    only after C10 shows nothing physical rests on them.
    pattern (owner + Claude, voice 20:16-20:18, DERIVED): in a squeeze the layer closest to the claims holds the
    strongest protections and keeps its storage and power; the layer closest to the physics (maintenance, safety
    records, research, open-reasoning AI use) is cut first; the crack shows later where nothing was counted.
    A repeat of a visible pattern is a forecast, not a black swan. ("gray rhino", Wucker: SRC-RECALL)
    not sourced: memory and storage price rises from data-centre demand (Claude, voice) — SRC-RECALL, PENDING

### Candidate checks from Luna's review (PROPOSED, not chosen; all SRC-RECALL, reports not read)

Source: JinnZ2 dispatch/returns/WO-FORM1/Luna-15.12-review.md (Luna, Muse Spark 1.3, self-report). Her read:
"Gauge-before-process is the load-bearing line: completion cannot be declared on an untested gauge."

```text
K1  UNDER LOAD, NOT ONLY AT REST        Tacoma Narrows 1940: static check passed, dynamic coupling unmodeled.
                                        test: the bend is tested under load cycling, not only at rest
K2  NO BARRIER SWAP WITHOUT FAULT PROOF Therac-25 1985-87: software interlock replaced hardware; race
                                        condition; error messages dismissed. test: replacing a physical
                                        barrier with a procedural one requires fault-injection proof
K3  ONLY BARRIERS IN SERVICE COUNT      Bhopal 1984: safety systems present but disabled or deferred under cost
                                        pressure. test: barrier count includes only barriers in service, with
                                        maintenance state attached
K4  STATE THE DESIGN BASIS              Fukushima 2011: hazard beyond design basis treated as impossible, not
                                        improbable. test: the criterion states its design-basis event and what
                                        beyond it voids "done"
K5  RECORD-TO-PHYSICAL SPOT AUDIT       Boeing door plug 2024: records said work done, work not done.
                                        test: sampled, unannounced checks that the record matches the hardware
fit (Claude, DERIVED)  K3 sharpens C3 (old wells: count barriers in service); K5 is the owner's field round
  turned into an audit rule (§15.11: the signed reading vs the well); K2 is the sensor-vs-manual question
  (§15.11: sensors added, missed corrosion) stated as a test
```

## 4. What blocks completion

```text
any check FAIL or VOID · any cut of an unmapped item (C10) · any cost row with no payer · any reading with no stated uncertainty (I1) ·
any open finding from C4 · a single run or single family only (C9) · any correction that overwrote an original (I4)
```

## 5. Being wrong (owner: "I'm willing to be wrong")

```text
E1  every "complete" carries a date and the runs it rests on
E2  a later failed check reopens it; the reopening is logged with the check, the reading and who found it
E3  the procedure itself is a gauge: when it passes something that later fails, log which check missed it and
    add or change a check (dated, beside the old text). The error log is the procedure's own calibration record
E4  a wrong call is data, not blame: the log names the check that missed, not a person
E5  failures are recorded and never buried (owner agreed, voice 20:11): the failure log is append-only like the
    record itself (I4); a failure that is hidden is a second failure
```

## 6. Source status (this session)

```text
C1, C2  National Academies, Macondo Well Deepwater Horizon Blowout (2012), ch. findings — fetched, quoted
C3      news report of the Blade root-cause analysis (KOMO); the RCA PDF itself failed to load — PENDING read
C4      Columbia Magazine on Vaughan's work — secondary, paraphrase; Rogers Commission not read — PENDING
C5      NPR and CBS on the House T&I report (2020) — secondary; report PDF not read — PENDING
C6      NBS Building Science Series 143 — fetched, quoted
C7      Flint Water Advisory Task Force final report (2016) — fetched, quoted
C8      SRC-RECALL — FCIC conclusions not retrieved — PENDING
standards  GUM (uncertainty), measurement system analysis (gauge R&R), ISO/IEC 17025 (lab competence) —
           SRC-RECALL, PENDING
```

## Falsifier

If a bend passes C1-C10 on repeated independent runs and still loses knowledge or moves load to an unnamed
bearer, the checks are incomplete: log the miss under E3 and add the check that would have caught it.
