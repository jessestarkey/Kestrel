# AI-2.4.1: Dataset Versioning and Immutable Snapshotting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-2.4](https://github.com/jessestarkey/Kestrel/issues/735) |
| Issue | [#736](https://github.com/jessestarkey/Kestrel/issues/736) |
| Performed by | Data Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-10(1) (partial) |

## What Was Done

The snapshot register sets how every training snapshot is made. A snapshot is named by its lakeFS commit, never a tag, and sits on its own protected branch, so garbage collection keeps its objects and no write or commit can change it. KESTREL's own content hash covers every object's path and SHA-256, so a changed object produces a new hash.

The snapshot script writes the snapshot record and the commit metadata, and the ledger event that binds the pipeline run to the content hash. The provenance-ledger key signs that entry in the HSMs. Retention follows DMP row 7: a snapshot is kept while any model in service, or one a fielded system can roll back to, names it in its AI-BOM, and retirement is refused otherwise.

Items to confirm on a live system:
- Branch protection on main and snapshots/* in the ml-training repository, and the garbage collection rules, owned by the Data Team, when lakeFS is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The snapshot register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/snapshots.yaml) | Real, in this repository |
| [The snapshot script](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/snapshot.py) | Real, in this repository |
| The lakeFS repository, its protection rules, and its snapshots | Notional, would exist in a live system |

## How It Was Verified

- [The training data test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_training_data.py) shows a substituted object fails verification, the content hash ignores listing order, and the ledger event binds the run to the hash. It refuses an object without vendor terms or provenance, and refuses retirement while a model in service traces to the snapshot.
- lakeFS facts come from its documentation: a commit ID is a digest of the commit's contents, protected branches allow only merges, and tags can be overwritten. Garbage collection removes an object only once no branch head holds it.
