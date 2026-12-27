# DA-3.5.1: Automated Key Rotation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-09-16, on the demo clock |
| Story | [DA-3.5](https://github.com/jessestarkey/Kestrel/issues/1041) |
| Issue | [#1042](https://github.com/jessestarkey/Kestrel/issues/1042) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-12 (partial) |

## What Was Done

Keys that Key Vault generates rotate on their rotation policies, at the KMP's cadence. Imported keys cannot rotate in place, so a daily job on the key import host reads every customer-managed key from both of its vaults. A key within 30 days of expiry gets a new version, generated in the nShield HSMs and imported into both vaults. A key missing from either vault is imported there.

Each spoke now has a recovery vault in US Gov Arizona, reached only through the recovery key network there, which is peered with the cloud hub. Key Vault's own replication goes only to its paired region on a best-effort basis, so the recovery vaults meet KMP Section 2's rule that recovery never waits on a key. Flow F42 lets only the key import host reach the spoke vaults and the recovery key network.

The job stops and pages the Security Team if two vaults hold different material, and it never overwrites either. A new etcd key version also needs a merge request, since each cluster's KMS setting names the version. Superseded versions stay enabled, so data encrypted under them stays readable.

## Artifacts

| Artifact | Kind |
|---|---|
| [The daily key job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/rotate-cmk.yml), its [import tasks](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/tasks), [the vault reader](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/observe.py), and [the decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/due.py) with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/test_due.py) | Real, in this repository |
| [The recovery key network](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/recovery-keys) and each spoke's [recovery vault](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/main.tf) | Real, in this repository |
| [Rule f42-key-import](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), and flow F42 in [the system description](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md) | Real, in this repository |
| [KMP, Section 2, Key Ownership and Vault Infrastructure](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| [KMP, Section 3, Key Lifecycle Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management) | Real, in this repository |
| [Decision CCB-2027-017](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The job's daily runs in Ansible Automation Platform, and each key's version history in both vaults | Notional, would exist in a live system |

## How It Was Verified

- The decision test confirms the job generates a key missing from both vaults and copies one missing from a single vault. It rotates a key 25 days from expiry, leaves one 31 days out alone, and stops on mismatched material.
- The key job's settings test confirms a key imported today expires after its year and 30 days' notice, and that the job ships unable to import until its wrapping step is set.
- The vault module's tests confirm a recovery vault takes its own short name in US Gov Arizona, and the recovery key network and every spoke plan with their values. They run in the Validate infrastructure workflow.
