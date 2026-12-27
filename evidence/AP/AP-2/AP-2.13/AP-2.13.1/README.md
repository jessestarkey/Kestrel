# AP-2.13.1: Signing Key Management and Infrastructure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-08, on the demo clock |
| Story | [AP-2.13](https://github.com/jessestarkey/Kestrel/issues/553) |
| Issue | [#554](https://github.com/jessestarkey/Kestrel/issues/554) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by AP-2.13.3 |

## What Was Done

The pipeline signs with two EC P-384 keys generated non-exportable in Key Vault's HSMs, release-signing in Platform Prod and devtest-signing in Platform Dev/Test. Each runner signs through Key Vault with its own workload identity, and only the protected release runner's identity may use the release key, so no job holds a key or a secret.

KESTREL cannot reach the public Sigstore transparency log, so signatures are stored beside each image in Artifactory instead. Admission trusts only the keys' public halves, kept in the repository. KMP version 0.9 records the arrangement, the yearly rotation with its overlap, and what happens when a signing key is compromised.

## Artifacts

| Artifact | Kind |
|---|---|
| [KMP, Section 3, Key Lifecycle Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management), version 0.9 | Real, in this repository |
| [The workload identities](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), with the signing key grants | Real, in this repository |
| [The admission configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission): Gatekeeper and Ratify values, the trusted keys, and the constraint | Real, in this repository |
| [Decision CCB-2027-036](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Key Vault's record of each signing key version and the release runner's sign operations | Notional, would exist in a live system |

## How It Was Verified

- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms Gatekeeper fails closed with Ratify, prod trusts only the release key, and each trusted key is a P-384 public key matching an HSM key in a platform vault. It also confirms the signing template signs by digest without the public transparency log, and only the release runner may use the release key. [A test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/test_check.py) proves it rejects ten broken settings, such as a webhook that fails open.
