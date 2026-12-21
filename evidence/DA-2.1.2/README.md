# DA-2.1.2: Document/Field-Level Encryption Enforcement at Creation/Ingestion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-28(1) (partial) |

## What Was Done

The ingest pipelines ask a selection library for the key on every write. It picks the most specific zone key for the bucket, prefix, and labels, and builds the SSE-C request headers, so no person chooses a key. A relabeled record is copied in place under its new key, which re-invokes the policy.

Each zone key is generated in the nShield security world and sealed to each pipeline host's TPM, so the application hosts need no path to Tier 0. Each rotates every year by copying every object in place under the new key. KMP Section 2 records the zone keys.

Items to confirm on a live system:
- That StorageGRID accepts SSE-C writes to buckets with Object Lock enabled.
- That the zone key ceremony and the TPM sealing run as recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The key selection library](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/zone_encryption.py), with its test | Real, in this repository |
| [The KMP](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2 | Real, in this repository |
| The zone key ceremony record | Notional |

## How It Was Verified

The selection test confirms each label picks its zone key, a wrong prefix picks none, and relabeling builds copy headers under the new key.
