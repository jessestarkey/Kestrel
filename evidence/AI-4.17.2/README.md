# AI-4.17.2: Privileged Config Change Alert Routing and Review Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.17](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-3(1) (partial), CM-3(4) (partial) |

## What Was Done

Each finding goes to the Security Team's triage analysts, who make none of these changes. The analyst confirms the change against an approved change request within one business day and records one of three dispositions on the finding.

A change matching an approved request closes, an emergency change closes once its record is filed, and a change with no request after one business day is opened as an incident under the IRP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| [The training config detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-config.yaml) | Real, in this repository |

## How It Was Verified

- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) requires the no-request disposition and the IRP escalation, and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) rejects a register with no escalation.
