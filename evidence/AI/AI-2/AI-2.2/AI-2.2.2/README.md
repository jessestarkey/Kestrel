# AI-2.2.2: Label Consistency/Anomaly Auditing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-2.2](https://github.com/jessestarkey/Kestrel/issues/729) |
| Issue | [#731](https://github.com/jessestarkey/Kestrel/issues/731) |
| Performed by | Data Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10 (partial) |

## What Was Done

A new audit script runs on every annotation batch before it may join a training snapshot. Ten percent of items are labeled twice and two percent carry gold answers. The batch is held when a label falls outside the schema, annotators agree on less than 85 percent of shared items, or an annotator scores below 90 percent on gold. A class distribution that moves more than 0.10 from the baseline also holds it.

The report names every item to send back for relabeling, including all of an annotator's items when that annotator fails the gold items. It also refuses an annotation from an inactive source, one without an identity, and an IL6 correction without its release record. cleanlab's model-based screen runs beside it under AI-2.1.

Items to confirm on a live system:
- The class distribution baselines per modality, owned by the Data Team, at the first audited batch.

## Artifacts

| Artifact | Kind |
|---|---|
| [The audit script](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/label_audit.py) | Real, in this repository |
| [The audit settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/annotation-sources.yaml) | Real, in this repository |
| Audit reports for each batch | Notional, would exist in a live system |

## How It Was Verified

- [The training data test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_training_data.py) passes a clean batch and holds ten broken ones, such as annotators who disagree, an annotator wrong on gold items, and a flipped class balance. It also confirms the failing item is named for relabeling.
