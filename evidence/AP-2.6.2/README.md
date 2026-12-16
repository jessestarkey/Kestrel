# AP-2.6.2: Quarantine and Alerting Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.6](https://github.com/jessestarkey/Kestrel/issues/525) |
| Issue | [#527](https://github.com/jessestarkey/Kestrel/issues/527) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-090](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial), SI-3(10) (partial) |

## What Was Done

A file ClamAV flags fails its scan job, so the build stops and nothing is signed or published. A quarantine job then runs at the end of the failed pipeline. For each flagged file, it:
1. uploads the sample to the quarantine repository, under the project's path and the pipeline's ID
2. records the ClamAV signature, its source, the project, the pipeline, and the job as properties on the sample
3. removes the pushed image or the mirror's cached copy it came from, only after the upload succeeds
4. writes a report listing each sample, and fails

The quarantine is a generic local repository in Artifactory. No virtual repository lists it, so no build resolves from it. Xray does not index it, and its archives cannot be browsed in the interface. Samples are kept, never deleted, for analysis.

Splunk keeps the quarantine job's events from the group's job event webhook and drops other jobs' events before indexing. It raises a high-severity finding when that job fails, naming the project and pipeline. The on-call analyst handles it as an incident under the IRP, since a malicious dependency is an incident rather than a failed test.

Items to confirm on a live system:
- That the quarantine job's identity can delete from a remote repository's cache, and that the cache refetches nothing until the version is blocked.
- A permission target on the quarantine repository that lets only the Security Team read it.
- The finding reaching the on-call analyst within the five-minute schedule, on a test sample.

## Artifacts

| Artifact | Kind |
|---|---|
| [The quarantine job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/malware-scanning.gitlab-ci.yml) and [its script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/malware_quarantine.py), tested on a real ClamAV log | Real, in this repository |
| [The quarantine repository](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/main.tf), with its OpenTofu test | Real, in this repository |
| [The Splunk detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/malware.yaml) and [the job event filter](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_malware_scanning.py), with its test of broken settings | Real, in this repository |
| A first quarantined test sample and its finding | Notional |
