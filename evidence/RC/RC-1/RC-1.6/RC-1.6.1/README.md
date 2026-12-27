# RC-1.6.1: Backup Health Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-31, on the demo clock |
| Story | [RC-1.6](https://github.com/jessestarkey/Kestrel/issues/1303) |
| Issue | [#1304](https://github.com/jessestarkey/Kestrel/issues/1304) |
| Performed by | Platform Team, with the Security Team for the Splunk configuration |
| Approved by | Configuration Control Board |
| Controls supported | CA-7 (partial) |

## What Was Done

Every backup job now reports to a new `backup` index in Splunk. A universal forwarder on the Veeam backup server reads its Veeam Backup event log, keeping only the job started and finished events. The shared home job now runs azcopy through a short wrapper, which posts one summary per run to the HTTP Event Collector over F10. The summary carries the job's name, its result, azcopy's exit code, the run's duration, and azcopy's end-of-job file counts. Its collector token comes from Platform Prod's vault under the job's own identity, and a new network policy lets the job reach only the collector's port.

The Splunk render generates a lookup of every job from `infra/backup`, with its system, objective, owner, and how old its last success may grow. Three detections read it. One fires on a failed job, and one fires when a job's last success is older than twice its policy's interval. The stale detection starts from the full job list, so a job that never reports is caught as well as one that fails. The third fires when a run takes more than twice its 14-day median.

The backup check now confirms the shared home job posts its summary under its own name with a token only its identity reads. The Splunk check accepts a source with no CIM data model only when it records why, since backup results fit none.

Built-in backups, PostgreSQL's and blob versioning, produce no job records. Their restorability is covered by the restore tests in Phase 2.

Items to confirm on a live system:
- The Veeam event log's name and its JobName, JobSessionID, and JobResult fields, on the installed release.
- That the azcopy image's shell and curl behave as the wrapper expects.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backup sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the backup detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/backup-health.yaml) | Real, in this repository |
| [The generated job lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/lookups/kestrel_backup_jobs.csv) and [the render](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| [The shared home job](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/confluence/backup.yaml) and [its network policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/namespaces/plat-prod/confluence.yaml) | Real, in this repository |
| [The backup check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check.py) and [the Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py), with their tests | Real, in this repository |
| [The Contingency Plan, draft 0.7](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| The first results in the backup index, one per job | Notional |
