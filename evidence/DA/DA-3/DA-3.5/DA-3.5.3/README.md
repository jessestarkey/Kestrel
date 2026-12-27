# DA-3.5.3: CMK Provisioning and Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-09-16, on the demo clock |
| Story | [DA-3.5](https://github.com/jessestarkey/Kestrel/issues/1041) |
| Issue | [#1044](https://github.com/jessestarkey/Kestrel/issues/1044) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-12 (partial) |

## What Was Done

The key register names all 20 customer-managed keys, in 8 spokes. Each spoke's clusters have an etcd key and a disk key, and each spoke's data services share one data key, so a key's loss or compromise stays inside one spoke and one use. Each key's spoke, purpose, data class, owner, and rotation become its tags in Key Vault, for Encryption Compliance Monitoring and Enforcement to read.

The AKS clusters already encrypt etcd and node disks under their spoke's keys. The portal database, report index, foundation model, training workspace, and agent tools take their keys as they are built. The Application Gateway, API Management, and the vaults hold no data of their own at rest, and the register records why each needs no key.

## Artifacts

| Artifact | Kind |
|---|---|
| [The key register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check.py), and [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/test_check.py) | Real, in this repository |
| [The AKS baseline module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/aks), which uses the etcd and disk keys | Real, in this repository |
| [KMP, Section 2, Key Ownership and Vault Infrastructure](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| [KMP, Section 3, Key Lifecycle Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| [Decision CCB-2027-017](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each key's first import into both vaults, with its tags | Notional, would exist in a live system |

## How It Was Verified

- The register check confirms every spoke with clusters has both cluster keys, covering the clusters it builds. Every managed service holding data has a key in its own spoke or a recorded exemption, and ML Dev/Test's data always has a key.
- Its test rejects ten broken registers, including a database with no key, a key for a service in another spoke, and ML Dev/Test data on platform keys. They run in the Validate infrastructure workflow.
