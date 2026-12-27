# DA-2.4.3: Encryption Compliance Monitoring and Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-09-30, on the demo clock |
| Story | [DA-2.4](https://github.com/jessestarkey/Kestrel/issues/1017) |
| Issue | [#1020](https://github.com/jessestarkey/Kestrel/issues/1020) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-28 (partial), SC-28(1) (partial) |

## What Was Done

Azure Policy evaluates every resource continuously and denies one created without its encryption. Policy cannot tell whether a key is the right one, so a Resource Graph query reports the key each resource is encrypted under. A comparison with the key register then finds any resource on platform keys, under another spoke's key or another purpose's key, or in a spoke whose register has no key for it.

A wrong key is a finding just as missing encryption is. Resources in US Gov Arizona are checked against their spoke's recovery vault. SQL's protector is not listed by Resource Graph, so Azure Policy's SQL rule covers it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The encryption at rest query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/encryption-at-rest.kql) | Real, in this repository |
| [The comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/encryption_compliance.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/test_encryption_compliance.py) | Real, in this repository |
| [The sample export](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/fixtures/encryption-export.json) the test runs on | Notional sample, filed here to show its content |
| [KMP, Section 2, Key Ownership and Vault Infrastructure](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| [Decision CCB-2027-018](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The query's scheduled runs, and any findings they raise | Notional, would exist in a live system |

## How It Was Verified

- The comparison's test confirms a storage account on platform keys, a workspace under another spoke's key, a disk under the wrong purpose's key, and storage in a spoke with no data key are each found.
- It also confirms that a correct cluster, a node disk, a hub disk, and a cluster in the recovery region pass. They run in the Validate infrastructure workflow.
