# Delivery: Release Record IDs on IL6 Model Corrections

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the IL6 enclave's owner would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The IL6 enclave's owner, under the interconnection agreement |
| Delivered | Confirmation that every model correction the enclave releases to IL5 carries its release record ID (notional) |
| Delivery date | DATE-PENDING |
| Received by | Data Team lead |
| Unblocks | AI-2.2.1 |

## What Was Delivered

The enclave's owner confirmed that its release review assigns each approved release a record ID. The ID travels with every model correction in the release's metadata over F13, and the cross domain transfer gateway can read it. The owner also confirmed that a correction its reviewers did not approve is never released.

## What It Allows KESTREL to Build

- Authenticating each IL6 model correction to its release record, which the annotation audit requires (AI-2.2.1 and AI-2.2.2).

## Limits and Open Terms

- KESTREL sees the release record ID, not the enclave's review itself, so it trusts the enclave owner's review for what the correction says.
- The first corrections arrive when the IL6 release feed becomes active in Phase 2.
