# POAM-2028-002 Reconciliation

*RC-1.2.1, RK-1.8.2, and RK-1.8.3. Written under SAR-2030-004 and RAR condition R-2. NOTIONAL: KESTREL is fictional, so every date and name below is invented.*

POAM-2028-002 tracked the three rebuild prerequisites US Gov Arizona lacked: the GitLab and Artifactory backups, a circuit path to an Arizona hub, and a copy of the OpenTofu state. The item closed as Completed on 2029-02-28. The security assessment found its first milestone recorded as met while the backup coverage baseline still listed both backups as planned. This record says whether the milestone was met when the item closed, and what the POA&M entry should now say.

## Finding

The first milestone was not met when the item closed. The record of it was wrong, and the closure rested on that record.

| Point | What the repository shows |
|---|---|
| The milestone's promise | Back up GitLab and Artifactory to the immutable store, and copy each root's OpenTofu state to Arizona, by 2029-02-20 |
| The POA&M's record | Done on 2029-02-19 |
| When it was recorded | In commit `2dd33c41`, the batch that recorded the second Phase 3 work. It was written as a catch-up record, not by the work itself |
| The coverage baseline at that commit | `infra/backup/coverage.yaml` listed the source repository and the artifact registry as `planned` |
| Any backup job | No. `infra/backup/jobs.yaml` held no GitLab or Artifactory job at that commit, or at any later commit before this work |
| A locked destination | No. `infra/landing-zone/backup/main.tf` held only the Veeam and Confluence containers. The 2028-11-30 rebaseline itself records that no container existed for either product |
| A restore test of either | No. No restore test record before 2030-03-12 restores either system, and the 2029-05 failover exercise measured only the alternate site's systems |
| The closure's evidence | `evidence/RK/RK-1/RK-1.8/RK-1.8.2/2029-02.md`, which lists the milestone as "Met on 2029-02-19" and points to no job, container, or restore |
| The state copy | No. The state accounts are built by the bootstrap outside the code, and no record in the repository shows a copy in Arizona |

The ISSO who verified the closure did so by review, against the monthly POA&M report. That report repeated the recorded milestone, so the review could not catch the error. No artifact the closure cited showed a backup of either system.

The second milestone, the Arizona hub in code, is supported by `infra/landing-zone/hub/main.tf`. The third, the rebuild rehearsal of one spoke, has no record in the repository either. It falls outside SAR-2030-004, so this record reports it without settling it.

## What was done

Owen Pritchard, the Platform Team lead, took the remediation on 2030-01-09. The Platform Team built both backups as code and restore-tested each one against the 4-hour objective.

| Date | Work |
|---|---|
| 2030-01-09 | The Platform Team lead set the 2030 restore test samples so both systems are restored by 2030-04-10 |
| 2030-02-11 | GitLab's backup identity, `gitlab-backup`, entered the workload identity register with write access to its own container |
| 2030-02-21 | GitLab's backup went in place: Gitaly's incremental server-side repository backups every 15 minutes, the database's write-ahead log every 5 minutes, and the configuration and secrets files each night |
| 2030-03-06 | Artifactory's backup went in place: the filestore copied every 15 minutes, never deleting at the destination, with the same database and configuration parts |
| 2030-03-12 | GitLab was restored in the isolated environment in 205 minutes, losing 10 minutes of data, inside its objective |
| 2030-04-02 | Artifactory's first restore took 265 minutes, 25 minutes over its recovery time. Gap `OVG-2030-001` recorded the miss |
| 2030-04-03 | The program manager approved an engineering change, `CHG-2030-0058`, that verifies release signatures in parallel |
| 2030-04-09 | Artifactory was restored again in 205 minutes, losing 5 minutes of data, inside its objective. The gap closed |

Each backup writes into its own container in the immutable backup store in US Gov Arizona, under a locked policy that keeps every version for a year. The jobs are in `infra/backup/jobs.yaml`, their settings in `infra/backup/services/`, and the restores in `infra/backup/restore-tests/`. The coverage baseline moved both systems to in place in version 2.2.

## What the POA&M entry should say

The entry should be corrected, not rewritten, so its history still shows what was recorded and when. The procedure's rebaselines cannot carry this change, since a rebaseline must be recorded before the date it moves. The correction therefore goes in its own list, which keeps the false record visible beside the corrected one.

- **Milestone 1.** Its done date becomes 2030-04-09, the day the second backup passed its restore test, if the state copy is confirmed by then.
- **Corrections.** One entry records the reopening on 2030-01-09, and one records the corrected done date, each citing SAR-2030-004.
- **Closure.** A new closure, verified by an ISSO outside the Platform Team by review, against an evidence record that names the jobs, the containers, and the two restore tests. The 2029-02-28 closure stays in the corrections list.
- **Condition C2.** The ISSM tells the government AO that the condition closed on a false record, and that the prerequisites it named are now shown.

The state copy is the one part of the milestone this work did not build. The Platform Team lead must show each root's state copy in Arizona before the new closure is verified. If it cannot be shown by 2030-04-15, the item stays open with its own milestone for the state copy.

## Why the record failed

The milestone was marked done by a catch-up batch that copied the plan's dates, rather than by the work. Nothing checked the POA&M against the coverage baseline. The backup check now fails any service job whose settings, store, or identity do not match it, and every system in the baseline is in place. A milestone that claims a backup can therefore be checked against `infra/backup/jobs.yaml` and a dated restore test.
