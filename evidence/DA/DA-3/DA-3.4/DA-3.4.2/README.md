# DA-3.4.2: Hardware Root-of-Trust Key Generation and Attestation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-05-15, on the demo clock |
| Story | [DA-3.4](https://github.com/jessestarkey/Kestrel/issues/1037) |
| Issue | [#1039](https://github.com/jessestarkey/Kestrel/issues/1039) |
| Performed by | Platform Team (Tier 0 administrators), with Fleet Operations’ key officers |
| Approved by | Configuration Control Board |
| Controls supported | SC-12(2) (partial), SC-12(3) (partial) |

## What Was Done

KESTREL’s most consequential keys are generated inside the HSMs and never exported in the clear. These are the root CA key, the fleet signing key, and the datalink key-encryption key, each under its own operator card set.

Each key is verified with `nfkmverify` before first use. In its default mode, the check compares the key’s original access rules with the key generation certificate the module issued when it made the key, and the result goes into the ceremony record.

In the cloud, Key Vault keys must be HSM-backed types. The vault module rejects a software key, and the plan rules check every key’s type, size, and curve again.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ceremony record for 2027-05-11 and 12](../DA-3.4.1/ceremony-2027-05-11.md) | Notional sample, filed here to show its content |
| [The HSM Security World Ceremony runbook](https://github.com/jessestarkey/Kestrel/wiki/HSM-Security-World-Ceremony), approved by the ISSM | Real, in this repository |
| [KMP, Section 3, Attestation](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| [The vault module’s test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/key-vault/tests/key_vault.tftest.hcl) that rejects a software key | Real, in this repository |
| The `nfkmverify` output for each key, attached to the signed ceremony record | Notional, would exist in a live system |

## How It Was Verified

- Each of the three keys passed `nfkmverify` at generation, as the ceremony record shows.
- The vault module’s tests reject a software key, and run in the Validate infrastructure workflow.
