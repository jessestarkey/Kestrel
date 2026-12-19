# AI-4.17.1: Privileged Training-Config Change Detection Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.17](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-3(1) (partial) |

## What Was Done

Splunk watches the ML Dev/Test activity log for twelve operations: role and policy assignments, managed identities and federated credentials, the workspace, compute, datastores, and storage policies. A merge that changes a training gate threshold file raises its own finding through a job the heavy forwarders keep.

A third detection watches these detections' own saved searches, so an edit outside the pipeline that would silence them raises a high finding.

Items to confirm on a live system:
- The activity log operation names on the first real changes, owned by the Security Team. Each operation name comes from Microsoft's resource provider operations reference for Azure RBAC.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training config detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-config.yaml) | Real, in this repository |
| [The platform test template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training-platform.gitlab-ci.yml) | Real, in this repository |
| Findings raised by real changes | Notional, would exist in a live system |

## How It Was Verified

- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) requires the detection to watch every operation the register lists and the threshold job to watch every threshold file. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) rejects an operation the detection does not watch.
- [The Splunk test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) rejects a detection over a GitLab job the forwarders drop.
