# RC-1.2.2: Backup Schedule/Retention/Scope Parameter Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-30, on the demo clock |
| Story | [RC-1.2](https://github.com/jessestarkey/Kestrel/issues/1290) |
| Issue | [#1292](https://github.com/jessestarkey/Kestrel/issues/1292) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CP-9 (partial), CP-10(2) (partial) |

## What Was Done

One policy per recovery objective is kept in `infra/backup/policies.yaml`. Each sets the schedule, the full backup, the copies kept, and how long the immutable copy is locked. The `4h` policy runs every 15 minutes with a daily full backup and keeps 35 daily and 12 monthly copies, locked for a year. The `24h` policy runs daily and keeps the same. The `7d` policy runs daily with a weekly full backup and keeps 7 daily and 4 weekly copies, locked for 28 days.

The backup check holds the policies to the Contingency Plan's Section 4 table, so the two cannot drift. It also fails any job slower than its system's policy, any job with a different full backup, and any immutable period shorter than the policy's retention. Its test rejects 30 broken copies, each for its own reason.

The directory, PKI, and CyberArk jobs use application-aware processing, so each copy is consistent and the directory restores without a crash recovery. The databases' transaction logs are already captured by PostgreSQL's point-in-time restore, which the baseline confirms at 35 days.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backup policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/policies.yaml) | Real, in this repository |
| [The job definitions](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) | Real, in this repository |
| [The backup check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check.py) | Real, in this repository |
| [The Contingency Plan, draft 0.6](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
