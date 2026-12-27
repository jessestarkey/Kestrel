# GV-5.2.3: Security Implementation Plan Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [GV-5.2](https://github.com/jessestarkey/Kestrel/issues/1450) |
| Issue | [#1453](https://github.com/jessestarkey/Kestrel/issues/1453) |
| Performed by | PMO ISSE Jordan Ellery, with the performer's team leads |
| Approved by | Program manager Dana Whitfield, for each revision |
| Controls supported | None. The SADD declines every control for this outcome, since none covers product selection and rollout sequencing |

## What Was Done

The plan is reviewed each quarter, since it tracks procurement and delivery rather than design. Each review is a recurring issue on the board, worked by the PMO ISSE and the team leads in four steps:

1. Compare each record's status with its story, and each phase's progress with its end date.
2. Confirm each phase's funding status with the budget lead, and each contract's status with the contracting officer.
3. List each dependency that slipped, and re-run the build's dependency order check.
4. List each product substituted or still awaiting its authorization check, and carry any change to a control's implementation into the SSP and the SCTM.

A review that changes the plan ends in a revision the program manager approves. A review that changes nothing is recorded on its issue, so the plan's currency shows either way. The plan's revision triggers stand between reviews, such as a product substitution or a SADD revision.

The first step is also automated. Each record carries its story's status from the board snapshot, and a check fails when a record lags the snapshot. A snapshot taken without rebuilding the plan therefore stops the Validate infrastructure workflow, rather than waiting for the quarter.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Security Implementation Plan's Periodic Review and Revision section](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/index.md#periodic-review-and-revision) | Real, in this repository |
| [The SIP check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/test_check.py) | Real, in this repository |
| The first quarterly cycle issue | Real, on the board |
| Each quarter's review record | Notional, would exist in a live system |

## How It Was Verified

- The SIP check fails a record whose status lags the board, a plan whose cadence is not quarterly, and a version history whose last row is not the plan's version. Its test proves each.
- The demo clock's pace check fails once a cycle passes its due date without a record, so a missed quarterly review stops the Validate infrastructure workflow.
