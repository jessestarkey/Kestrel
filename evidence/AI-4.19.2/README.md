# AI-4.19.2: Training Secrets Vault Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | ML Team, with the Platform Team |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | IA-5(7) (partial) |

## What Was Done

No training job needs a vault secret today. A secret one later needs comes from ML Dev/Test's Key Vault at run time, granted to the training identity in the workload register.

The job gate refuses a job definition with an environment variable or input that looks like a credential. Workspace-scoped secret features are not used, and notebooks are refused with saved outputs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_job_gate.py) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) fail a vault secret the identity is not granted.
