# AI-9.7.2: Model Registry Retention Policy Compliance Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-9.7](https://github.com/jessestarkey/Kestrel/issues/944) |
| Issue | [#946](https://github.com/jessestarkey/Kestrel/issues/946) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2(3) (partial) |

## What Was Done

In the first month of each quarter, the model-registry-hygiene job writes the retention report. It shows each family's window, the versions it holds, those held past the window and why, and what the period removed beside what remains, so a deleted dependency is visible.

The minimum rollback depth is one prior certified version, the recovery path Rollback/Kill-Switch Mechanism Validation rehearses. A family whose prior version is missing from the registry fails the job, and a Splunk detection raises it for the ML Team. A family with one certified version has nothing to roll back to yet, so it is not flagged.

The SADD's design intent describes a monthly report, while the ConMon field gives a quarterly cadence. KESTREL follows the ConMon field for the report and keeps the monthly cleanup under Stale/Orphaned Model Version Detection and Cleanup.

## Artifacts

| Artifact | Kind |
|---|---|
| [model_hygiene.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/model_hygiene.py), report | Real, in this repository |
| [The model monitoring detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-monitoring.yaml), rollback depth | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), model registry hygiene | Real, in this repository |
| The first quarterly report, in July 2029 | Notional, at its first cycle |

## How It Was Verified

- The test confirms the report lists each family and its removals, and fails when a family's rollback target has left the registry.
- The model monitoring check fails a first-party family with no window, a rollback depth of zero, and a hygiene job whose events are not kept.
