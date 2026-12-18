# DA-2.4.2: Confidential Computing and Column Level Encryption

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Mission Team 1 |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-28(1) (partial), SC-39(1) (partial) |

## What Was Done

The analyst portal's database is administered by the Platform Team but owned by Mission Team 1. Its detection locations, analyst notes, saved queries, and workspace notes are now marked in the column register for Always Encrypted, with randomized encryption. `columns.py` renders the schema with the column master key, the column encryption key, and each encrypted column. The master key, `ae-portal`, is a new entry in the key register in the Mission Team 1 Prod vault, and only the portal's workload identity may unwrap with it. Geolocation is held as text, since Always Encrypted does not encrypt the spatial types.

A new evaluation, `infra/crypto/confidential-computing.yaml`, covers every workload in the ML and mission team spokes. It found none that needs confidential computing today, on stated grounds such as screened provider staff, dedicated hosts, and customer-managed keys. It lists what reopens the evaluation. Any confidential deployment must verify attestation before its workload receives a key, release keys only to approved images, and measure its performance cost.

The column check fails a mission content column left in plaintext, an encrypted column the rule does not require, a deterministic text column without a BIN2 collation, and a master key outside the key register or the owning team's spoke. The confidential computing check fails a workload with no evaluation and an evaluation without grounds, triggers, or attestation before key release. KMP Section 2 describes both.

Items to confirm on a live system:
- Whether confidential virtual machines are offered in the US Gov regions and on Azure Dedicated Host, should a trigger make one required.
- That the portal's queries work against the randomized columns.
- The column encryption key, produced from a privileged access workstation at the first migration.

## Artifacts

| Artifact | Kind |
|---|---|
| [The column register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/columns.yaml) and [its renderer and check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/columns.py), with its test | Real, in this repository |
| [The rendered portal schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/sql/portal-database-schema.sql) | Real, in this repository |
| [The key register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml), with `ae-portal` | Real, in this repository |
| [The confidential computing evaluation](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/confidential-computing.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_confidential.py), with its test | Real, in this repository |
| [KMP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| The column master key in the Mission Team 1 Prod vault | Notional, would exist in a live system |

## How It Was Verified

- The column check confirms each mission content column another team administers is encrypted under a registered key in the owning spoke.
- Its test rejects an analyst note in plaintext, a deterministic column without BIN2, and a key in another team's spoke.
- The confidential computing check confirms every workload is evaluated, and its test rejects 11 broken copies.
- The key register check and its test still pass with the new key.
