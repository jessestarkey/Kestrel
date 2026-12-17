# RC-1.7.1: Backup Policy/Retention Compliance Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

A weekly job now measures each protected resource's applied settings against its objective's policy: the policy applied, the schedule, the copies kept, and the lock period. It reads an export of what Veeam and Azure Backup protect. Each divergence is reported under the objective it failed, naming who changed the setting and when, so the exception process can act on a local override. Retention shorter than the DMP's records floor for the same data is also reported as a records finding.

Two of today's databases rely on point-in-time restore alone, which keeps at most 35 days against their policy's year. They are recorded as retention gaps, to be bound to vaulted long-term retention by 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The compliance monitor](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/monitor.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_monitor.py) | Real, in this repository |
| [The sample protection export](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/fixtures/protection-export.json) | Notional, a test fixture |
| [`coverage-gaps.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage-gaps.yaml), the retention entries | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4, Compliance and coverage | Real, in this repository |
| The weekly export from Veeam and Azure Backup | Notional |

## How It Was Verified

- The monitor finds each planted divergence in the sample export, with its objective, who changed it, and when, and flags the records finding.
- It leaves each compliant resource unreported.
