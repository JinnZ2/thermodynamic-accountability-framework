# Read-depth audit: pre-registration (2026-11-29)

Co-authored. CC0. This file and `claims.json` were committed before any claim was re-read for this audit. Results go in `RESULTS.md` and `results.json`, and this file is not edited afterwards. Any deviation from the plan gets a dated note in RESULTS.md.

## Question

How often does a claim that Perplexity entered from a shallow reading of a source change when the source is read verbatim?

- A shallow reading is a search result, an abstract, or an LLM extraction pass.
- Background: this session, four claims entered at shallow depth were later found wrong: Milwaukee, the design string, the Chetty n, and the AJCA instrument. A fifth wrong statement, about non-filers, was made in chat. All were caught only when a later task forced a re-read. That gives a reason to test the rate. It is not itself a rate.

## Population

`claims.json`: 55 claims (C01–C55).

- **Coverage:** every numeric, scope, design or coverage claim entered in DRT v0.1 (fixtures F1, F3, F4), PGL v0.1 (§4, §4b, ROOTS), and PRT v0.1 (coverage table, fixtures), plus the chat statement on non-filers.
- **Depth at entry:**
  - SNIPPET: 5 claims (search-result text)
  - SNIPPET_OR_ABSTRACT: 27 claims (the PGL doc said "search-snippet or abstract depth" without separating the two)
  - EXTRACTED: 20 claims (an LLM read the full text and answered a prompt; Perplexity did not read the passage)
  - UNRECORDED: 3 claims (repository fixtures from an earlier session)
- **Pilot:** 5 claims are marked `pilot: PILOT_CHANGED`. They were already found wrong in a non-blind pass before registration.

## Method

1. Get the full text by direct download (`curl`), with no LLM in between. PDFs are converted with `pdftotext`. HTML is stripped to text with a stdlib parser. Repository claims are read with `git show` at the pinned commit.
2. Search the text for the claim's numbers or key phrases, and record the verbatim passage (up to about 400 characters) with its locator.
3. Classify each claim:
   - **CONFIRMED:** a verbatim passage states the claim, including its scope (group, place, years, unit).
   - **CHANGED:** a verbatim passage contradicts the claim's number, scope, design or attribution, or the claim is materially narrower or broader than the passage. Subtype: NUMBER, SCOPE, DESIGN, ATTRIBUTION.
   - **NOT_FOUND:** the full text was obtained but no passage supports or contradicts the claim.
   - **UNREADABLE:** the full text could not be obtained as text. The fallback order is: direct download, then an alternate official copy. No LLM extraction is used for classification.
4. Each classification carries its quote, so a reader can recheck it.

## Metrics (fixed before reading)

- **Primary:** change rate = CHANGED / (CONFIRMED + CHANGED), by depth at entry. This is reported for all claims and for the blind subset (pilot excluded), with Wilson 95% intervals.
- **Secondary:** the NOT_FOUND rate by depth (a claim with no locatable passage is unsupported, even if not contradicted).

## Decision rule (fixed before reading)

The proposal is to add a `read_depth` field to DRT `MeasurementRoot`, with levels SNIPPET, ABSTRACT, EXTRACTED, VERBATIM, UNRECORDED and CONSTRUCTED.

- If the **blind subset** has at least one CHANGED claim at a given depth, or a NOT_FOUND rate of at least 10% at that depth, then roots at that depth are **capped at DERIVED**: they cannot make a chain MEASURED, and they carry a `READ_DEPTH_CAP` flag.
- If a depth has zero CHANGED claims and a NOT_FOUND rate under 10% in the blind subset, roots at that depth get a **flag only** (`READ_DEPTH_BELOW_VERBATIM`) and no cap.
- CONSTRUCTED fixtures are exempt, because nothing was read.
- VERBATIM requires a recorded quote and locator.

## Known limits

- **The reader is not independent.** Perplexity entered the claims and also judges them. The quotes in `results.json` exist so that another reader (Claude, Kimi or the user) can check the judgments.
- **The sample is small.** With n of about 20 per depth, intervals are wide, so the result is a rate for this session's entries and not a general rate.
- **Some depths are mixed.** SNIPPET_OR_ABSTRACT combines two depths, because they were not separated at entry.
