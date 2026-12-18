# RC-1.3.1: Native Backups

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

Six services cannot take a Veeam agent or Azure Backup, so each one exports itself into a staging share on the backup server, under a register of service exports. Four use the service's own scheduled export or backup. Panorama and the Infoblox Grid already exported daily, as a second copy behind code and replication. The fabric controller now exports its configuration each night through a configuration export policy that the OpenTofu builds, to a remote location set at build. Configuration Manager's own Backup Site Server task now runs each night, set by an Ansible role, to a share on the backup server.

A Veeam file job copies each staging folder under its system's backup policy, with its own job key, to the hardened repository and on to the alternate site and US Gov Arizona. Each export appears in the backup job lookup, so Splunk raises a failed or stale export like any other job. The coverage baseline now lists the fabric controller and the Configuration Manager site, each verified against the code that schedules it.

## Artifacts

| Artifact | Kind |
|---|---|
| [`exports.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/exports.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_exports.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_exports.py) | Real, in this repository |
| [The fabric controller export policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/main.tf) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/tests/aci.tftest.hcl) | Real, in this repository |
| [The service exports role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/service_exports/tasks/configmgr.yml) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/export-services.yml) | Real, in this repository |
| [`jobs.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml), [`coverage.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml), and [`security.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4, Services the backup platform cannot enroll | Real, in this repository |
| The fabric controller remote location and the first scheduled exports on the live services | Notional |

## How It Was Verified

- The exports check passes six exports, and its test rejects 13 broken registers, including a native export with no schedule and a staging path no Veeam job copies.
- The backup coverage check passes 29 systems and 10 jobs, and the security check confirms each new file job has its own key and staging path.
- The OpenTofu test for the fabric controller confirms the export policy runs nightly, in JSON, without secure fields.
- The Splunk apps render and match their committed copies, with each new export job in the lookup.
