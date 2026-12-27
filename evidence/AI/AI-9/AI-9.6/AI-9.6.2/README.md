# AI-9.6.2: Non-Trusted Model Source Usage Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-9.6](https://github.com/jessestarkey/Kestrel/issues/941) |
| Issue | [#943](https://github.com/jessestarkey/Kestrel/issues/943) |
| Performed by | Security Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8(3) (partial) |

## What Was Done

An untrusted result fails its model source job, and [the detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-source.yaml) raise it to the Security Team with the artifact digest and the deployment. A second detection reads the Kubernetes audit log for any InferenceService whose storage URI is not the registry by digest. It names the namespace and the identity that deployed it.

A service account as the deploying identity points to a broken promotion path, and a person to a deliberate bypass. A source is approved only in the register through review, never by suppressing the alert.

Items to confirm on a live system:
- That the AKSAudit request object carries the InferenceService's storage URI at the path the detection reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-source.yaml) | Real, in this repository |
| [The rendered Splunk app](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |

## How It Was Verified

- The Splunk render and check confirm the detections and that the model source jobs' events are kept.
- The script test confirms every untrusted case is reported with its reason.
