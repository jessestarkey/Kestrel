# AP-3.1.2: Live Data Use Approval and Preproduction Handling Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer), with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3(2) (partial) |

## What Was Done

The privacy officer set up the [live data register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/live-data.yaml), which records every decision on live data in a preproduction environment.

- **The request.** A Live Data Use Request in the service desk. The ISSO confirms the receiving environment's controls against the test data register.
- **The decision.** The privacy officer and the owning zone's intelligence mission lead decide it together.
- **An approval.** Names the data, the environment, the controls it relies on, the retention, and the disposal of the data and every derived copy. It expires within a year, and the ISSO verifies the disposal before the record closes.
- **Refusals.** Recorded the same way, so the register shows what was turned down.

The first decision, LDA-2028-001, records the standing approval for ML Dev/Test to hold the training data F18 releases. It relies on per-researcher workspace isolation, the training access list, and the 120-day workspace end, each of which ML Dev/Test enforces.

## Artifacts

| Artifact | Kind |
|---|---|
| [The live data register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/live-data.yaml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/testdata.py) | Real, in this repository |
| The service desk request type and each request record | Notional, would exist in a live system |

## How It Was Verified

- The check confirms each approval relies only on controls its environment enforces, expires within a year, and names its retention, disposal, and derived copies. An expired approval without a verified disposal fails it.
- The test rejects an approval with a control its environment lacks, no disposal, an over-long term, no deciders, or a lapsed term, and accepts a recorded refusal.
