# AI-7.3.2: Evaluation Data Access Scoping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-7.3](https://github.com/jessestarkey/Kestrel/issues/869) |
| Issue | [#871](https://github.com/jessestarkey/Kestrel/issues/871) |
| Performed by | ML Team, with the ISSO |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

The evaluation identity reads only the held-out and adversarial partitions and writes only its results, and the training access register now lists that grant. The training identity's grant names neither partition, so the separation holds in both directions.

Each newly labeled item is assigned by [eval_partition.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/eval_partition.py) from the SHA-256 of its identifier, with 15 percent held out. An item's partition never moves between cycles, so the evaluation set cannot drift into training.

The ML Team lead and an ISSO re-attest both halves each quarter from the role assignments on each container, recorded with the other recertifications.

Items to confirm on a live system:
- That the evaluation containers and their per-container data roles are created with the training storage, under TR-07.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), partitions, assignment, and attestation | Real, in this repository |
| [The training access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), the ml-evaluation grant | Real, in this repository |
| [The assignment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/eval_partition.py) | Real, in this repository |
| Quarterly attestations | Notional, from the first cycle |

## How It Was Verified

- The check confirms the partitions are not training stores, the training grant names none of them, and the evaluation grant names each and no training store.
- The script test confirms the held-out share is within three points of 15 percent over 4,000 items, and an item keeps its partition.
