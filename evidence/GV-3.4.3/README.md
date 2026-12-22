# GV-3.4.3: Periodic Counterfeit Component Rescan

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-11(3) (full) |

## What Was Done

The SCRM plan's Section 5 now sets a yearly rescan of every hardware class in service against the four receipt indicators. The order runs from the less-controlled sites to the most controlled: the operating sites, then the alternate site, then the data center.

The rescan reads the firmware each device runs and compares it with the verified record, and it looks hardest at parts a vendor has serviced. The data center's rescans start in Phase 2, and the stations' and avionics' in Phase 3 under CCSD tailoring action 4. The first rescan falls due within a year of the baseline inspection.

## Artifacts

| Artifact | Kind |
|---|---|
| [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/test_check.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 5 | Real, in this repository |
| Each rescan record, held in Jira | Notional |

## How It Was Verified

- The check fails when a class in service has gone longer than the rescan cadence since its last inspection or rescan.
- It fails when the rescan order or the firmware comparison is missing.
