# RC-1.3.2: Custom Backups

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Platform Team automation lead |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

The automation platform keeps its state in its own PostgreSQL database, and no installer backup was confirmed for its containerized install. So a custom export runs `pg_dump` in custom format each night, from a systemd timer on the database host, under the service exports role. The job reads its SFTP key from CyberArk at run time, never from disk. It writes the dump to the staging share, where a Veeam file job copies it under the 24-hour policy.

A wrapper runs the export command and checks the file it produced. The file must exist, be written in this run, meet a minimum size, and carry the PostgreSQL dump header. The wrapper then reports succeeded or failed to Splunk under the export's own job name, so a bad dump alerts like a failed backup. The register names each custom export's owner and the defect queue a failure opens. Jira's export is planned until Jira is deployed, due 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [`exports.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/exports.yaml), the aap-database and service-desk entries | Real, in this repository |
| [The export wrapper](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/scripts/verify_export.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/scripts/test_verify_export.py) | Real, in this repository |
| [The automation platform tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/service_exports/tasks/aap.yml) and [the settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/service-exports-settings.yml) | Real, in this repository |
| [The Splunk lookup builder](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| The first nightly dump and its Splunk result on the live host | Notional |

## How It Was Verified

- The wrapper test passes eight cases, rejecting a missing file, an old file, an undersized file, a file without the dump header, and a failed command.
- The exports check confirms the custom export names its owner, its credential safe, and its verification.
- The rendered backup lookup lists the aap-database job at the 24-hour objective.
- ansible-lint passes the role, and the settings test confirms the timer, the unit, and the forwarder input.
