# AI-9.8.3: Model Decommissioning Execution and Verified Completion Record

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Tomás Herrera, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-12 (partial) |

## What Was Done

The decommission tool builds a model's steps from its disposal list, with each method and the team that carries it out. It verifies a storage scan, a key review, and an identity review, and fails if any named asset survives.

It writes the completion record only when verification is clean and, where they apply, the provider's confirmation and the IL6 acknowledgment are attached. The model owner and an ISSO sign it, and the registry entry becomes retired.

The model registry hygiene report reads each completion record, and fails on any manifest a decommission left behind. No model has been retired, so the register holds no records.

Items to confirm on a live system:
- That the Platform Team's storage sweep reaches each resting place the artifact register lists.

## Artifacts

| Artifact | Kind |
|---|---|
| [The decommission tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/decommission.py) | Real, in this repository |
| [The disposal register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/disposal.yaml), record | Real, in this repository |
| [The registry hygiene job](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/model_hygiene.py), decommissioned | Real, in this repository |
| [AISP Section 8](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#8-model-disposal), decommissioning | Real, in this repository |

## How It Was Verified

- The test plans a decommission, zeroizes the aircraft copy, keeps the logs, and adds the vendor and IL6 steps where they apply.
- The test refuses a record with a survivor, a missing review, a missing confirmation, or a missing signer.
