# AI-9.2.2: Drift Threshold Alerting and Investigation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-9.2](https://github.com/jessestarkey/Kestrel/issues/929) |
| Issue | [#931](https://github.com/jessestarkey/Kestrel/issues/931) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

A structured feature raises a finding when its distance exceeds 0.10. Unstructured inputs raise one when at least 30% of the embedding's 16 components exceed it, over a seven-day window of at least 500 samples. A model may set its own values in the register.

Each finding goes to the ML lead, with the Security Team where manipulation is possible, within five business days. The adjudicator records one of three dispositions against the model version. A genuine shift opens a retraining request, an upstream fault opens a ticket and holds the window out of retraining, and manipulation is an incident under the IRP.

No finding may be cleared by recomputing the reference from recent data. The reference changes only with a new certified version or a seasonal reference declared in advance. The cloud and onboard detection models also retrain from feedback, so their findings are adjudicated with the feedback channel's alerts. A new Splunk detection raises each failed drift job.

## Artifacts

| Artifact | Kind |
|---|---|
| [The input drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/input-drift.yaml), investigation section | Real, in this repository |
| [The model monitoring detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-monitoring.yaml), input drift finding | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), input drift | Real, in this repository |

## How It Was Verified

- The check fails a register with two dispositions, manipulation not handled as an incident, no joint adjudication with the feedback channel, and a finding cleared by recomputing the reference.
- The check confirms the drift job's events are kept and a detection raises a failed run.
