# DA-1.9.4: DMP Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team lead |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12 (partial) |

## What Was Done

The intelligence mission leads approved the retention periods for their data, and the privacy officer approved the handling of personal information and each minimization rule. The Security Team reviewed the plan against the SADD. The Configuration Control Board then approved version 1.0.

The plan is reviewed each year and whenever a payload vendor, a data type, or a records schedule changes, including the records officer's confirmation of the component items.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Approval and Periodic Review | Real, in this repository |
| The approvals and the board decision | Notional |

## How It Was Verified

- The DMP check fails on a retention entry with no approver, or a type holding personal information that the privacy officer did not approve.
