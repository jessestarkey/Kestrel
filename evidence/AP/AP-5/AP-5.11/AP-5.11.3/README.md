# AP-5.11.3: Evidence Export Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AP-5.11](https://github.com/jessestarkey/Kestrel/issues/677) |
| Issue | [#680](https://github.com/jessestarkey/Kestrel/issues/680) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(6) (partial) |

## What Was Done

Each quarter, and on demand before an assessment, the Platform Team exports the current evidence set as OSCAL 1.1.2 assessment results.

- **The export.** [`export.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/export.py) writes one result for the period the export covers. Every current pipeline artifact and evidence record becomes an observation with a link to it in the repository. Each observation carries its activity, outcome, controls, freshness, and hash.
- **Gaps travel with it.** The freshness report's stale and missing controls are carried as properties of the result, so assessors see what is absent.
- **No findings.** A finding is the SCA's judgment in the traceability artifact, so the export records none.
- **One way.** The flow runs only outward, so a correction is made at the source and the next export carries it. Each piece of evidence keeps a stable identifier from export to export.

ASP Section 6 states the export, its cadence, and its one-way flow.

## Artifacts

| Artifact | Kind |
|---|---|
| [The export](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/export.py) and [NIST's OSCAL 1.1.2 assessment results schema](https://github.com/jessestarkey/Kestrel/blob/main/tools/oscal/oscal_assessment-results_schema.json) | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |
| Each quarter's export, handed to the traceability artifact | Notional, would exist in a live system |

## How It Was Verified

- The test builds an export from a notional release and confirms one observation per current artifact or record. It confirms no findings, the missing controls as properties, catalog-form control identifiers, and stable identifiers.
- NIST's OSCAL 1.1.2 assessment results schema accepts the export, validated with the same validator the SSP and POA&M use.
