# AI-9.1.2: Drift Threshold Alerting and Retraining Trigger

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Kendra Voss, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Each first-party model's alert and critical limits now live in its model card, so it is watched against the limits it was certified on. Each use case's limits are set in the register.

A metric past its alert limit for consecutive windows alerts the ML Team and the owning team. It also opens a retraining cycle through the training project's pipeline trigger with the job's own token.

A metric past its critical limit also trips the target's kill switch through kill_switch.py, with the switch the canary register names. A detection raises each failed window.

A second detection raises drift that coincides with an abuse, input drift, or feedback finding within seven days, for the Security Team under runbook AR-06.

Items to confirm on a live system:
- That each training project's job token allowlist admits the model monitoring project.
- That each training pipeline accepts the KESTREL_ACTION retraining-candidate variable.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model cards](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml), drift_limits | Real, in this repository |
| [The output drift decision](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/output_drift.py), act and start | Real, in this repository |
| [The model monitoring detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-monitoring.yaml), output drift | Real, in this repository |
| [The kill switch tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill_switch.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), output drift | Real, in this repository |

## How It Was Verified

- The test confirms an alert needs its persistence, a recovered window clears the streak, and a critical value acts at once.
- The test confirms an alert opens retraining through the trigger API and a critical level also trips the switch through kill_switch.py.
- The check confirms each retraining project trains its model or is the use case's canary rollback project.
