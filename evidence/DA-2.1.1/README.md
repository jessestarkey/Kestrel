# DA-2.1.1: Classification-Label-to-Encryption-Policy Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [DA-2.1](https://github.com/jessestarkey/Kestrel/issues/1005) |
| Issue | [#1006](https://github.com/jessestarkey/Kestrel/issues/1006) |
| Performed by | Data Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-152](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the outcome's claims rest on enforcement at write |

## What Was Done

The mapping is four tiers rather than one rule per marking. Data lake objects take a per-zone key, personal and free-text columns in KESTREL-built databases take column encryption, the service desk database takes transparent encryption, and every other store takes its volume or service key. Every CCSD row is in a tier but row 13, and every key comes from the existing key ownership tiers.

Six zone keys cover four buckets. The payload vendor label picks the key within a zone, and the shared reports bucket keeps one key for each team's prefix. DMP Section 5 states the same tiers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The label-to-encryption mapping](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/label-encryption.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_label_encryption.py), with its test | Real, in this repository |
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Section 5 | Real, in this repository |

## How It Was Verified

The check holds every tier to customer-managed keys, every zone key to the storage baselines' buckets, prefixes, and label values, and every labeled column to its encryption. Its test rejects 14 broken copies.
