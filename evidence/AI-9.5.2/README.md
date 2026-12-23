# AI-9.5.2: Canary Test Failure Alerting and Rollback Trigger

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-9.5](https://github.com/jessestarkey/Kestrel/issues/938) |
| Issue | [#940](https://github.com/jessestarkey/Kestrel/issues/940) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-6 (partial) |

## What Was Done

One failure reruns the canary at once, since a single miss can be noise. A failure on the rerun acts without waiting for a person. A must-refuse or marker canary rolls the target back to its prior certified configuration, and a known-answer canary opens a retraining review and alerts the owning team.

The kill switch is tripped instead when no prior configuration exists, or when the canary still fails after a rollback. Today every system prompt is at its first version, so a repeated must-refuse failure on a language model use case would trip its kill switch.

A prompt rollback releases the use case's prior prompt version through the owning project's pipeline. canary.py starts it through GitLab's pipeline trigger API with the canary job's own CI_JOB_TOKEN, so no trigger token is stored. A model target trips its switch instead, since a model rollback is the ML cluster administrators' operator action and never reruns a pipeline.

A kill sets the target's switch in the [rollback and kill-switch register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill-switch.yaml) through kill_switch.py, under the canary identity. A use case's switch goes on, and an agent is held to read-only, since suspending an agent waits on its session snapshot. The person detection and onboard targets sit outside the AI gateway, so their failures alert the owning team. A Splunk detection raises every failed canary job for the owning team and the Security Team.

Items to confirm on a live system:
- That each owning project's job token allowlist admits the model monitoring project.
- That each owning project's prompt release pipeline accepts the KESTREL_ACTION, KESTREL_TARGET, KESTREL_CANARY, and KESTREL_REASON variables.
- That the canary identity holds a role that writes only the gateway's kill-switch and containment named values.

## Artifacts

| Artifact | Kind |
|---|---|
| [The canary register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canaries.yaml), failure policy | Real, in this repository |
| [The canary script](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canary.py), act and start | Real, in this repository |
| [The model monitoring detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-monitoring.yaml), repeated canary failure | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), canary testing | Real, in this repository |
| [The kill switch tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill_switch.py) | Real, in this repository |
| The prompt release pipelines in each owning project | Notional |

## How It Was Verified

- The test reruns a first failure, rolls back a repeated must-refuse failure in the owning project, and trips the kill switch with no rollback target or after a rollback. It opens a retraining review for a known-answer failure, and clears a canary that held.
- The test confirms the trigger request goes to the project's trigger/pipeline path with the action as a variable.
- The test confirms a kill sets the use case's named value through kill_switch.py, a model target trips its API switch, an agent is held to read-only, and a target with no switch alerts.
- GitLab's pipeline trigger endpoint and variable form were checked against its pipeline trigger documentation.
