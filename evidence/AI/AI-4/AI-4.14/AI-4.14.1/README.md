# AI-4.14.1: Model Signing Key Management and Infrastructure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.14](https://github.com/jessestarkey/Kestrel/issues/791) |
| Issue | [#792](https://github.com/jessestarkey/Kestrel/issues/792) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since key management belongs to the Data focus area's cryptographic outcomes and the KMP |

## What Was Done

KMP Section 3 now records model artifact signing. KESTREL's trained models are signed with the devtest-signing key that AP-2.13 built, held non-exportable in Key Vault's HSMs, so no new key was created.

The signing identity is runner-ml, the ML Team's pipeline identity, which already holds Key Vault Crypto User on that one key. The key rotates with the image signing keys.

The revocation path is decided before the first signature. If the key or runner-ml is compromised, every model it signed is re-evaluated, and only those whose run record, AI-BOM, and scan attestation still verify are re-signed. Signed/Hashed Reference Models uses the same identity.

## Artifacts

| Artifact | Kind |
|---|---|
| [KMP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| The artifact signing section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) confirm runner-ml holds the key in the workload register and the KMP records the signing identity, and reject a signer without the key.
