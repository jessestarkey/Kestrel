# AI-9.1.3: Model Health/Performance Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Jordan Ellery, PMO ISSE |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

A Splunk model health dashboard now shows each target's drift level by model and serving digest, the targets at alert, and the metrics past their limits.

It also shows retraining cycles, kill switches tripped, the other monitoring jobs, and each serving version beside its source validation. Only the kestrel_model_health role reads it, which the model owners, the PMO ISSE, and the government AO's representatives hold.

Items to confirm on a live system:
- That the kestrel_model_health role is mapped to its Entra group on the search head.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model health dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/model-health.yaml) | Real, in this repository |
| The rendered dashboard in the kestrel_detections app | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), output drift | Real, in this repository |

## How It Was Verified

- The view check confirms every index and lookup the dashboard reads is defined.
- The output drift check confirms the dashboard carries the register's id, only its readers' role, and keys its trend to the serving version.
