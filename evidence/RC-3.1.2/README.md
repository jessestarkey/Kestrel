# RC-3.1.2: RTO/RPO Validation against Actual Recovery Test Results

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [RC-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Dana Whitfield, program manager |
| Approved by | The program manager, for the Contingency Plan's Section 3, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2(3) |

## What Was Done

The recovery objectives are now held to measured results. Each restore test and failover exercise records the system restored, its objective, how long the restore took, and how much data it lost. A result that misses its objective opens a gap, and the program manager closes it one of two ways. An engineering change funds the work that brings the restore inside the objective. A revised objective lowers the figure, the business impact analysis carries it, and the exposure goes through risk acceptance.

The program manager reviewed the objectives against Phase 1 on 2028-06-30. No restore test or failover exercise has run, so no objective is yet backed by a measurement. Phase 1 proved that every system backs up at least as often as its recovery point, but nothing yet shows a restore finishing inside its recovery time. The objectives stay as approved. The review names the first quarterly restore round, the first full identity restore, and the first failover exercise as the results to measure next.

## Artifacts

| Artifact | Kind |
|---|---|
| [`objective-validation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/objective-validation.yaml) | Real, in this repository |
| [The objective validation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_objectives.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_objectives.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 3, Holding the objectives to results | Real, in this repository |
| Restore test and failover exercise measurements | Notional, none yet run |

## How It Was Verified

- The check passes with no measurements and the 2028-06-30 review.
- Its test passes 16 cases. They reject a missed objective with no gap, a revised objective the analysis never carried, a disposition someone else approved, and a review that miscounts its results.
- The business impact check still passes, so the objectives the review kept are unchanged.
