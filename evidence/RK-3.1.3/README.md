# RK-3.1.3: Prioritization Periodic Recalibration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-4 (partial) |

## What Was Done

The PMO ISSE recalibrates the model each quarter, first by 2029-03-31. Each recalibration reads the deviation log and the flaws exploited in the wild or against KESTREL that quarter, and records what it found. Three deviations in one direction since the last recalibration bring the next one forward, within 30 days. So does a change to the risk scales, the tolerance bands, the VPMP's tiers, or the mission criticality ratings. Any change raises the model's version, and the whole backlog is re-ranked, so the queue holds one vintage of priority.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ranking model](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_ranking.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_ranking.py), its recalibration block | Real, in this repository |
| [Risk Management Program Charter, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#5-enterprise-remediation-ranking-model), with tables written by [ranking.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.py) | Real, in this repository |
| The first quarterly recalibration's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The check fails when a recalibration is overdue, a record omits what it read, a change does not raise the version and re-rank the backlog, or three deviations in one direction go 30 days without a recalibration. Its test rejects each, with dates built from the demo clock.
