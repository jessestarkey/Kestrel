# RK-3.1.2: Cross-Team Remediation Prioritization Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-4 (partial) |

## What Was Done

The ISSM chairs a weekly forum of the team leads and the PMO ISSE. Each lead states the team's remediation hours for the week, and the forum assigns work in rank order until those hours are spent. Fleet items keep their rank and are worked in the next OT maintenance window.

Working an item out of order is a deviation, recorded with the item, its rank, the item it jumped or was deferred behind, the direction, the reason, and the approver. The ISSM approves a deviation within one team. The steering committee approves one that moves capacity between teams or defers a directive or a known exploited item, through its decision log. A deviation that moves a POA&M milestone rebaselines that item, so no second schedule exists, and a finding no capacity can reach goes to the Risk Acceptance Process. Each month the forum reports its deviations to the steering committee. None has been recorded yet, since the first weekly forum follows the model's approval.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ranking model](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_ranking.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_ranking.py), its forum and deviations blocks | Real, in this repository |
| [Risk Management Program Charter, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#5-enterprise-remediation-ranking-model), with tables written by [ranking.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.py) | Real, in this repository |
| The ranked queue and deviation records in Jira | Notional |

## How It Was Verified

- The check fails on a deviation missing its reason, approved by the wrong authority for its scope, citing a committee item the log lacks or a POA&M item that does not exist, or dated after the clock. Its test rejects each.
