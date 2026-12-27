# DA-1.3.2: Provenance Metadata Capture and Immutable Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DA-1.3](https://github.com/jessestarkey/Kestrel/issues/972) |
| Issue | [#974](https://github.com/jessestarkey/Kestrel/issues/974) |
| Performed by | Data Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4(2) (partial), AU-9(3) (partial) |

## What Was Done

Every object the ingest gate admits, and every processing step that changes a record, now adds an entry to the provenance ledger that [`infra/catalog/ledger.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ledger.yaml) defines. An entry names the record, its feed and flow, the step, the SHA-384 hashes of its inputs and output, and the identity that ran it.

- **Chained and signed.** Each entry carries the hash of the entry before it, and a new key in the nShield HSMs signs it with ECDSA P-384. An edit, a deletion, a reordering, or a forged signature breaks the chain. Even the ledger's own key cannot rewrite an entry, because the next entry still carries the old hash.
- **Immutable storage.** The ledger sits in its own StorageGRID bucket, with versioning and compliance-mode Object Lock, which no administrator can lift. The ingest gate and the pipelines may only add entries, and the verifiers and the catalog may only read them.
- **Retention.** Each entry is locked 10 years, the longest fixed period in the DMP's retention schedule. The Data Team extends the locks on entries for records kept for the life of the system.

[`provenance.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/provenance.py) writes and verifies entries and renders the bucket policy from the ledger file. The signing key was added to the cryptographic inventory and given its own online card set in the security world, held by two Data Team key officers. DMP Section 2 describes the ledger and its retention.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ledger definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ledger.yaml), [its library](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/provenance.py), and [the bucket policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ledger/bucket-policy.json) | Real, in this repository |
| [The cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) and [the security world](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml) | Real, in this repository |
| [The provenance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_provenance.py), [the feed check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_feeds.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_feeds.py) | Real, in this repository |
| [DMP, Section 2, Provenance and Anomaly Detection](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#2-provenance-and-anomaly-detection) | Real, in this repository |
| The ledger bucket, its entries, and the key ceremony record for the signing key | Notional, would exist in a live system |

## How It Was Verified

- The provenance test builds a signed chain and proves the verifier reports an edited entry, a deleted entry, a dropped first entry, and a swap. It also reports an entry re-signed with another key or with the ledger key, and an unsigned entry.
- The feed check confirms the bucket keeps compliance-mode Object Lock and versioning, and that no grant could delete an entry or lift its lock. It confirms the writers may only add entries and the signing key matches the inventory.
- The feed check's test proves a governance-mode lock, a writer that may delete or read, and a reader that may lift the lock are each rejected.
