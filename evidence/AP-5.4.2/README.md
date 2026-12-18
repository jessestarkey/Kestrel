# AP-5.4.2: Registry Retention Policy Compliance Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2(3) (partial) |

## What Was Done

On the first of each month the hygiene job writes a retention report. It lists what was held past its window and why, what was deleted, any application below the rollback depth of one, and any fielded release missing from the registry.

A departure fails the job, and Splunk raises it in the Platform Team's registry queue. The Platform Team reviews the reports each quarter, as ASP Section 5 records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retention report](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/registry_hygiene.py) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-audit.yaml) | Real, in this repository |
| The monthly reports and quarterly reviews | Notional, would exist in a live system |

## How It Was Verified

- The hygiene test confirms an application with no prior release is below the depth, and a fielded release missing from the registry is a departure.
- The Artifactory check confirms the ASP states the same windows as the retention rules.
