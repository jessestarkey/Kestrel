# AP-5.3.2: Non-Trusted Registry Usage Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial) |

## What Was Done

A container that resolves outside the runtime registry list fails the registry source job, and Splunk raises a high finding for the Security Team. The Security Team treats it as a possible incident under the IRP, since a deployment bypassed admission.

Splunk also reads the clusters' Kubernetes audit log every 15 minutes. It raises any workload created or changed with an image outside Artifactory, other than the AKS-managed images in their own namespaces. The finding names the identity that deployed it.

Items to confirm on a live system:
- The AKSAudit field names in the detection match the first audit records in the k8s index, owned by the Security Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-audit.yaml) | Real, in this repository |
| [The registry source job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml) | Real, in this repository |
| The findings and their incident records | Notional, would exist in a live system |

## How It Was Verified

- The Splunk render check and its test pass with both detections, and the heavy forwarders keep the registry source job's events.
