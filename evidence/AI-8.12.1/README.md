# AI-8.12.1: Secure Enclave/TEE Deployment for on-Device Inference

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.12](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-39(1) (partial) |

## What Was Done

The onboard model register now sets how every onboard model resists extraction. The onboard detection model runs inside the aircraft's trusted execution environment, and its weights stay encrypted under AES-256-GCM everywhere else. Each certified version has its own content key, wrapped under a key-encryption key that the nShield HSMs generate under the datalink card set. Only the aircraft's crypto module holds that key-encryption key.

The module releases the content key only after the enclave's measurement of the runtime and the package digest matches the certification record. On a mismatch it releases nothing, and the model does not load. Tamper detection, a crash, or a zeroize command over the authenticated uplink destroys the key. Where the enclave's accelerator cannot hold the full model, the ML Team fields a quantized one and records the trade in the model card.

KMP Section 3 and AI/ML Security Plan Section 5 state the rules, and the security world now lists onboard model keys under the datalink card set. The manufacturer's enclave specification is filed beside this record. Fleet Operations proves it on the spare aircraft in Phase 2.

Items to confirm on a live system:
- Key release and model load on the spare aircraft, and a refused load after a changed runtime measurement.
- Zeroization on a simulated tamper event on the spare aircraft.

## Artifacts

| Artifact | Kind |
|---|---|
| [The onboard model register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/onboard-models.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_onboard_models.py), with its test | Real, in this repository |
| [The security world](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml), with onboard model keys under the datalink card set | Real, in this repository |
| [KMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management), onboard model keys | Real, in this repository |
| [The AI/ML Security Plan, Section 5](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#5-ot-and-safety-critical-ai-risk-assessment-and-architecture) | Real, in this repository |
| [The manufacturer's delivery](delivery-onboard-tee.md) | Notional |
| The sealed model on the spare aircraft | Notional, would exist in a live system |

## How It Was Verified

- The onboard model check confirms every onboard model is listed and proven on a spare aircraft in Phase 2. It confirms the CNSA algorithms, and that the card set protects onboard model keys.
- It confirms the key is released only after attestation and that tamper, a crash, and an uplink command each zeroize it.
- Its test rejects 16 broken registers, among them a key released despite a mismatch and a missing tamper trigger.
