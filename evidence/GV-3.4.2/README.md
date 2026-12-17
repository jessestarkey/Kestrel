# GV-3.4.2: Counterfeit and Tamper Detection at Receipt

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-10 (full), SR-11 (full), SR-11(1) (full), SR-11(2) (partial), SR-9 (partial), SR-9(1) (partial) |

## What Was Done

The SCRM plan's Section 5 now fixes the four indicators every receipt is checked against: packaging and seals, markings, serial and lot numbers, and physical characteristics. It also sets the reporting path for a suspect part, namely its source, GIDEP, the contracting officer, and the ISSM. Inspection repeats when an item returns from service, repair, or travel.

The Platform Team's receiving staff were trained on the indicators. They then gave the hardware already in service a baseline inspection against the manufacturers' records, eight component classes in all, and every class passed. Fleet Operations takes the same training before the fleet arrives in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/test_check.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 5 | Real, in this repository |
| Each inspection record, with its photographs, held in Jira | Notional |

## How It Was Verified

- The check fails when an inspection misses an indicator, is made by a team not yet trained, or records a quarantine not reported to every party on the path.
- It fails when a component class in service has no inspection.
