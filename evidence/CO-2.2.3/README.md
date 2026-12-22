# CO-2.2.3: Assessment Completion Tracking and Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), Marcus Oyelaran |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each cycle that moves past scheduled is recorded from assignment through to a delivered determination. A cycle more than 30 days late must record its report to the AO, and a cycle that has opened must have an assigned assessor.

The ISSM runs the completion report each quarter. It counts the cycles delivered, in progress, assigned, slipped, and not started. It also lists every control whose last determination has aged past its tier's interval, so an unassessed control shows as a finding rather than a blank. The first run found one cycle assigned, the ATO assessment, and nothing slipped. It also listed three accepted provider authorizations renewing within 180 days: the parent organization's, the cross domain service provider's, and the CSSP's.

## Artifacts

| Artifact | Kind |
|---|---|
| [The assessment calendar](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_assessments.py) and its test | Real, in this repository |
| [The Compliance Program Plan, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Compliance-Program-Plan#2-control-assessment-scheduling-and-assessor-coordination), whose calendar table the check writes | Real, in this repository |
| The cycle records in Jira | Notional, would exist in a live system |

## How It Was Verified

- The check fails if a record names no scheduled cycle, status, assessor, or assignment date, or was assigned after the clock.
- It fails if a delivered cycle has no determination date, if a cycle slipped more than 30 days without a report to the AO, or if a cycle opened with no assessor.
- Its test shifts the whole schedule two years into the past and confirms both the slip and the missing assignment are caught.
