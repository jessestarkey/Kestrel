# AI-2.3.2: Access Control on Raw Training Data Stores

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the privacy officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(11) (partial) |

## What Was Done

The training zone's raw prefix, where frames wait for person review, is designated restricted. A new storage principal for the raw reviewers is the only person group that may write it, and the ML Team and the Data Team's pipeline now reach only the lakeFS prefix.

The training privacy register names the two Data Team reviewers and each one's need for unredacted frames, caps the group at four, and requires the data engineer entitlement bundle. The catalog scan and the backup service reach the prefix read-only.

The Data Team lead and the privacy officer re-attest the list each quarter, and the storage check refuses any other principal that could write the prefix.

Items to confirm on a live system:
- The raw prefix grants on StorageGRID and the group's membership in Entra ID, owned by the Data Team, when the training zone is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The storage baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml) | Real, in this repository |
| [The training zone bucket policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/bucket-policies/kestrel-ml-training.json) | Real, in this repository |
| [The training privacy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/training.yaml) | Real, in this repository |
| Quarterly re-attestation records | Notional, would exist in a live system |

## How It Was Verified

- [The storage test](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/test_check.py) rejects the ML Team reading frames before review and a training zone with no raw review prefix.
- [The training privacy test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_training.py) rejects a member with no stated need, an oversized group, and an overdue re-attestation.
