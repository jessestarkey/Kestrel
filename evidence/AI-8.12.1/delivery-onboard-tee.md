# Delivery: Onboard trusted execution environment specification

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the aircraft manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft manufacturer, which supplies the onboard trusted execution environment and the crypto module |
| Delivered | The enclave's security specification, its attestation format, its zeroization behavior, its accelerator limits, and the manufacturer's security evaluation of the enclave with its scope (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations, with the ML Team |
| Unblocks | AI-8.12.1, AI-8.12.2 |

## What Was Delivered

The manufacturer delivered five items. First, the enclave's security specification, which keeps decrypted model memory inside the enclave and out of the host's reach. Second, the attestation format, a measurement of the inference runtime and the model package digest that the crypto module checks before it releases a key. Third, the zeroization behavior: tamper detection, a crash of the enclave, and a zeroize command over the authenticated uplink each destroy the key and the decrypted weights. Fourth, the accelerator limits inside the enclave, which bound the model size it can run at mission frame rates. Fifth, the manufacturer's own evaluation of the enclave, which covers storage and debug interface attacks but not power analysis.

## What It Allows KESTREL to Build

- The onboard model register, `infra/crypto/onboard-models.yaml`, with the sealing, attestation, and zeroization rules (AI-8.12.1).
- The extraction test's scope, which adds the paths the manufacturer's evaluation leaves out (AI-8.12.2).

## Limits and Open Terms

- The accelerator limits mean the full onboard detection model may not fit, and the ML Team records any quantized model in its model card.
- The enclave's firmware is the manufacturer's, so its updates arrive through the signed release list and start a new extraction test.
- The evaluation does not cover power analysis, so the yearly test carries that path itself.
