# RC-2.2.1: Encryption Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [RC-2.2](https://github.com/jessestarkey/Kestrel/issues/1315) |
| Issue | [#1316](https://github.com/jessestarkey/Kestrel/issues/1316) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, CCB-2027-093 |
| Controls supported | CP-9(8) (partial) |

## What Was Done

The SIP had Veeam encrypt each backup set under a key rooted in the nShield HSMs, but Veeam reaches a key manager only over KMIP. Entrust KeyControl Vault for KMIP fills that gap. It has a node in each site's Tier 0 segment, and its keys sit under the nShield security world.

Each Veeam backup job is encrypted under its own key pair there. Veeam encrypts each session with AES-256 under a new storage key and wraps it with the job's public key. The private key never leaves KeyControl. The copy job keeps each source job's key, so a system's copies at the alternate site and in Arizona form one backup set.

The jobs register now names each job's encryption, and the veeam_security role applies the key manager, each job's key, and a traffic rule that encrypts every Veeam data path. Veeam does not encrypt traffic inside one network without that rule. The role fails if any job is still unencrypted.

Copies reach the immutable store only over HTTPS at TLS 1.2 or later. The store uses infrastructure encryption and its customer-managed key. The Panorama and Infoblox exports are staged on the backup server, on a disk its KVM host encrypts.

Copies taken before encryption stay locked until their period ends, under each store's own encryption. The role lists them, and the last expires by 2029-03-31.

Veeam asks its key manager for RSA-OAEP with SHA-1, below CNSA 1.0. The cryptographic inventory records it under mitigation M11, since the backup data itself is AES-256.

Items to confirm on a live system:
- The KMIP connection between the backup server and both KeyControl nodes, and each job's key pair in KeyControl.
- That a copy job keeps its source's key on the installed Veeam release, rather than asking for its own.
- How the encryption options attach to each job type on the installed release, before the role's first run.
- The list of backups still holding unencrypted restore points after the first run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backup access and encryption register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_security.py), with its test | Real, in this repository |
| [The jobs register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) and [the veeam_security role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/veeam_security) | Real, in this repository |
| [The KeyControl nodes in the inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/inventories/datacenter/hosts.yml), and [the cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) | Real, in this repository |
| [The Contingency Plan, version 0.8](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4, and [the KMP, version 0.15](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2 | Real, in this repository |
| Each job's encryption state after the first run | Notional |
