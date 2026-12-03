# AP-2.22.2: Build Infrastructure Access Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-27, on the demo clock |
| Story | [AP-2.22](https://github.com/jessestarkey/Kestrel/issues/582) |
| Issue | [#584](https://github.com/jessestarkey/Kestrel/issues/584) |
| Performed by | Platform Team, with each team lead |
| Approved by | Configuration Control Board |
| Controls supported | CM-5(5) (partial) |

## What Was Done

Twice a year, the Platform Team and each team lead review every pipeline identity's vault grants and Azure roles, each runner's GitLab scope and protection, and who may approve the protected release runner. Anything a pipeline no longer uses is removed, and the review is recorded. The review runs as part of AMP Section 6's workload campaign, which now names these explicitly.

The first cycle is its own board issue, [#1635](https://github.com/jessestarkey/Kestrel/issues/1635), due 2028-04-27.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, Section 6, Access Review](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#6-access-review), version 1.4 | Real, in this repository |
| The first cycle issue, [#1635](https://github.com/jessestarkey/Kestrel/issues/1635), created by [`tools/github/recurring.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| [Decision CCB-2027-028](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each review's record | Notional, would exist in a live system |

## How It Was Verified

- The demo clock's pace check fails once any cycle passes its due date without a record, so a missed review stops the Validate infrastructure workflow.
