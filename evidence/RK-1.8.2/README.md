# RK-1.8.2: POA&M Milestone Monitoring and Status Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-02, on the demo clock |
| Story | [RK-1.8](https://github.com/jessestarkey/Kestrel/issues/1534) |
| Issue | [#1536](https://github.com/jessestarkey/Kestrel/issues/1536) |
| Performed by | KESTREL ISSM |
| Approved by | Configuration Control Board |
| Controls supported | PM-4 (partial) |

## What Was Done

The ISSM reviews every open item each month, through a recurring issue on the board. The first review is due 2027-12-31. An owner reports a slip before the milestone's date, and the ISSM records it as a rebaseline with its reason, marking the item Delayed if its completion moves. A missed interim milestone with an unchanged completion date is treated as a slip.

Open items go to the AO by severity in the monthly summary, and milestone status in the quarterly report, under the Continuous Monitoring Plan.

## Artifacts

| Artifact | Kind |
|---|---|
| [The POA&M procedure](https://github.com/jessestarkey/Kestrel/wiki/Plan-of-Action-and-Milestones), version 1.0 | Real, in this repository |
| [The POA&M check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/test_check.py) | Real, in this repository |
| The first monthly review's issue on the board | Real, on the GitHub board |
| [Decision CCB-2027-052](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The POA&M check passes on the register. Its test builds a sound sample, an open item and a closed one, which passes, and fourteen broken versions, which each fail for their own reason. Both run in the Validate infrastructure workflow on every change.
- The check rejects a milestone or completion date passed with no escalation, a rebaseline recorded after the slip, and a moved completion still marked Ongoing.
- The board lists the December review as its own issue, due 2027-12-31.
