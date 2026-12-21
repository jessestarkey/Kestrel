# RS-2.3.3: Immutable Evidence Storage

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-10 (partial) |

## What Was Done

Evidence goes to a StorageGRID bucket under compliance-mode Object Lock for 1095 days, with versioning, two copies in the data center, none at the alternate site, and no backup. Platform services are off. Four Security Team grants reach it by prefix, and no grant can delete.

Each item is hashed with SHA-384 at collection. Each custody record carries the hash of the one before it, so an edit, deletion, or reordering breaks the chain. Splunk raises a refused request, an attempted deletion, and a request from outside the segment.

Items to confirm on a live system:
- That StorageGRID enforces the rendered bucket policy, including its prefix conditions.
- That platform services are off for the bucket.

## Artifacts

| Artifact | Kind |
|---|---|
| [The evidence store register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/evidence-store.yaml), [its custody library](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/evidence.py), and [the rendered bucket policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/evidence-bucket-policy.json) | Real, in this repository |
| [The evidence store detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/evidence-store.yaml) | Real, in this repository |

## How It Was Verified

The custody test confirms the record chains, refuses seven bad entries, and catches five kinds of tampering. The check confirms the lock covers the longest retention class and the rendered policy matches the register.
