# DI-4.3.2: Alert and Response Workflows

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(1) (partial) |

## What Was Done

Each finding now leads to an owned disposition. The drift job opens a Configuration Finding request in Jira Service Management to the asset's owning team, and notes the request when a later run no longer sees the finding. A high finding also raises a Splunk detection to the on-call analyst at once. A medium or low one goes to a new asset-owners queue in the routing register.

CMP Section 6 now states the disposition steps. The owning team closes the request as fixed, as a baseline change made through Section 2, as a false positive the Security Team accepts, or as a deviation the board approves. The severity table already in Section 6 sets the deadlines, 24 hours, 7 days, and 30 days, and the register check holds the job to that table. An overdue finding shows on the compute dashboard and is raised at the weekly detection review.

Items to confirm on a live system:
- The service desk's Configuration Finding request type and its ID, and the Assets search the inventory export runs, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/configuration-drift.yaml) | Real, in this repository |
| [The routing register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/routing.yaml) | Real, in this repository |
| [The drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/drift.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/test_drift.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-configuration-drift.yml) | Real, in this repository |
| [CMP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The service desk requests and their dispositions | Notional, would exist in a live system |

## How It Was Verified

- The drift job's test confirms one request per new finding and none for a standing finding.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6. One case routes a severity to a queue routing.yaml lacks.
- The Splunk render and its check pass with the new source, the cluster runtime query, and the detections.
