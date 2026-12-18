# RC-1.6.3: Backup Integrity/Restorability Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team for the Splunk configuration |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9(1) (full) |

## What Was Done

A job that wrote a corrupt copy still reports success, so job monitoring cannot see silent corruption. Every Veeam backup job and copy job now runs a full health check on the last Friday of each month. The check rereads every block of the latest restore points against their checksums, in each repository and object store, and Veeam repairs what it can.

The veeam_jobs role sets the health check on every job from the jobs register. Veeam reports each result to Splunk, and a new detection raises any failure to the job's owner queue at the severity its recovery objective sets. The finding stays open until a new copy passes. The shared home job is not a Veeam job, so azcopy now stores each file's MD5 with its copy, and the quarterly restore tests sample both kinds.

Contingency Plan Section 4 states the monthly check and how a failure is handled.

Items to confirm on a live system:
- The health check cmdlet's parameters and the job cmdlets that accept them, on the installed Veeam release, owned by the Platform Team, by 2029-01-31.
- The text Veeam writes for a failed health check, which the detection matches, owned by the Security Team, by 2029-01-31.
- That the first monthly run completes inside its window on the largest repository, owned by the Platform Team, by 2029-01-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The jobs register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml), with its health check settings | Real, in this repository |
| [The veeam_jobs role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/veeam_jobs) | Real, in this repository |
| [The shared home job](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/confluence/backup.yaml) | Real, in this repository |
| [The backup health detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/backup-health.yaml) | Real, in this repository |
| [The verification check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_verification.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_verification.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| Each month's health check results | Notional, would exist in a live system |

## How It Was Verified

- The verification check fails if the health check is not monthly and full, or if any job kind in the register is not covered.
- It fails if the shared home job stops storing MD5 hashes, or if the role, the detection, or the Contingency Plan loses its part.
- Its test rejects nine broken copies, and the Splunk render and its check pass with the new detection.
- Veeam's documentation confirms that health checks run on backup and copy jobs and on object storage repositories.
