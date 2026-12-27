# DA-3.5.2: Key Hierarchy and BYOK

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-09-16, on the demo clock |
| Story | [DA-3.5](https://github.com/jessestarkey/Kestrel/issues/1041) |
| Issue | [#1043](https://github.com/jessestarkey/Kestrel/issues/1043) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-12 (partial) |

## What Was Done

KMP Section 3 sets the hierarchy. The nShield security world protects every key the HSMs hold, and the customer-managed keys generated there wrap the data-encryption keys each service uses. No data-encryption key wraps another key.

Bring your own key follows Azure's process. Each vault holds a key exchange key, an RSA-HSM key of 3072 bits that Key Vault generates with only the import operation. Entrust's BYOK tool wraps the HSM key under it, and Key Vault unwraps it only inside its own HSMs. Keys meant for import carry export under a wrapping key, the one permission that process needs, and row 13 keys never carry it.

The job's nShield wrapping step is written from Entrust's BYOK guide, and the job refuses to import until it is set, so no key reaches a vault another way.

## Artifacts

| Artifact | Kind |
|---|---|
| [KMP, Section 3, Key Lifecycle Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| [The daily key job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/rotate-cmk.yml), its [import tasks](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/tasks), [the vault reader](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/observe.py), and [the decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/due.py) with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/test_due.py) | Real, in this repository |
| [Decision CCB-2027-017](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Entrust's BYOK guide for Azure, and the wrapping command the Tier 0 administrators set from it | Notional, would exist in a live system |

## How It Was Verified

- The register check rejects a key generated outside the HSMs, a key smaller than 3072 bits, and a command link key in the cloud.
- The key job's settings test confirms the job ships with no wrapping command and refuses to import without one. They run in the Validate infrastructure workflow.
