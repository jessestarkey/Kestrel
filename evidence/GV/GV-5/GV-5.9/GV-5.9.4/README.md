# GV-5.9.4: SCTM Automation via Machine-Readable Format (OSCAL) for Tool-Based Control Traceability

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-30, on the demo clock |
| Story | [GV-5.9](https://github.com/jessestarkey/Kestrel/issues/1483) |
| Issue | [#1487](https://github.com/jessestarkey/Kestrel/issues/1487) |
| Performed by | KESTREL ISSM, with the PMO ISSE |
| Approved by | Configuration Control Board, recorded |
| Controls supported | None, since this outcome claims no control and reconciles the SSP's |

## What Was Done

The matrix is kept as OSCAL rather than a spreadsheet. Its rows live in the SSP's OSCAL file as implemented requirements, each with its designation, its SADD outcomes, its evidence links, and its implementation status by component. The same build writes both the SSP and the SCTM page from one set of sources, so each control's implementation is stated once.

The workflow validates the OSCAL against NIST's 1.1.2 schema, loads it with compliance-trestle, and reconciles it with the SCTM page on every change.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OSCAL form of the SSP](https://github.com/jessestarkey/Kestrel/blob/main/docs/06-ssp/kestrel-ssp.oscal.json) | Real, in this repository |
| [The reconciliation check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sctm/check_ssp.py) and [its test of disagreements](https://github.com/jessestarkey/Kestrel/blob/main/tools/sctm/test_check_ssp.py) | Real, in this repository |
| [The Trestle check](https://github.com/jessestarkey/Kestrel/blob/main/tools/oscal/trestle_check.py) | Real, in this repository |
| [Decision CCB-2027-029](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The import of the matrix into eMASS from the OSCAL | Notional, would exist in a live system |

## How It Was Verified

- The reconciliation check confirms all 423 controls agree between the SCTM and the SSP, and a test proves seven kinds of disagreement are rejected. Both run in the Validate infrastructure workflow on every change.
- The Trestle check confirms the OSCAL carries one implemented requirement per SCTM control.
