# AI-8.14.1: Model Version Rollback Capability

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-8.14](https://github.com/jessestarkey/Kestrel/issues/921) |
| Issue | [#922](https://github.com/jessestarkey/Kestrel/issues/922) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-10(4) (partial) |

## What Was Done

Each first-party model in ML Prod now serves as a blue-green pair of KServe InferenceServices behind one Istio VirtualService. The prior certified version stays loaded at one replica on the warm side. A rollback tool builds the weight change that sends all traffic there, so an ML cluster administrator returns the model in one action with no pipeline run.

The rollback restores the whole serving configuration certified with that version. The tool refuses a target that is not certified for the cloud, not older than the live version, or no longer marked certified in the model registry. A withdrawn version is therefore never reloaded. The time allowed follows the model's mission criticality, ten minutes for a mission-essential model. The incident response action for a rollback now names the tool in place of a pipeline redeploy. No model version is certified yet, so the first pair forms when Certification to Field registers a second version.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rollback and kill-switch register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill-switch.yaml) | Real, in this repository |
| [The rollback tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/rollback.py) | Real, in this repository |
| [The response actions, model-rollback](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/threat-protection.yaml) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) | Real, in this repository |

## How It Was Verified

- [The kill-switch check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_kill_switch.py) holds the register to the gateway register, the application inventory, the response actions, the playbooks, the detections, the gateway root, and the AISP. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_kill_switch.py) breaks each rule and runs the tools on invented versions and sessions dated in 2099.
- The test proves the tool picks the newest older certified cloud version, refuses a withdrawn target or a warm side holding another version, and refuses a vendor-hosted model.
