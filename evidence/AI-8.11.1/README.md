# AI-8.11.1: Model Artifact Encryption at Rest

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Owen Pritchard, Platform Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-28(1) (partial) |

## What Was Done

The model artifact register lists eleven places a model version comes to rest, from the registry to the aircraft. Each names its key: a customer-managed key, a training zone key, a sealed package, or a TPM-bound host volume.

The register follows each version past the storage services, onto each serving node's image cache under host encryption, the staging hosts, and the transfer gateway. The registry's filestore placement is pending until the Platform Team confirms it on the instance.

Each quarter the ML Team reconciles the register with the registry's pull events and the transfer records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model artifact register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/model-artifacts.yaml) | Real, in this repository |
| [The CMK register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml) | Real, in this repository |
| [The onboard model sealing](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/onboard-models.yaml) | Real, in this repository |
| [AISP Section 7, Model artifact encryption](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) | Real, in this repository |

## How It Was Verified

- [The model artifact check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_model_artifacts.py) resolves each key against the register that owns it, and fails when a first-party model or a model transfer has no resting place. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_check_model_artifacts.py) refuses 13 broken copies.
