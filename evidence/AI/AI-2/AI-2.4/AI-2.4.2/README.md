# AI-2.4.2: Lineage Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-2.4](https://github.com/jessestarkey/Kestrel/issues/735) |
| Issue | [#737](https://github.com/jessestarkey/Kestrel/issues/737) |
| Performed by | ML Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-10(2) (partial) |

## What Was Done

A lineage script reads the snapshot records and the registry's AI-BOMs and answers both directions. Back from a fielded model, it names every snapshot, source feed, record, release approval, vendor term, and base model behind it. Forward from a suspect feed, record, snapshot, or base model, it names every model version that reached it, including models fine-tuned from an affected base.

The AI-BOM generator refused models trained from scratch, which would have left them out of lineage. It now writes their AI-BOM without a base component. The data poisoning runbook uses the forward query to scope retraining.

## Artifacts

| Artifact | Kind |
|---|---|
| [The lineage script](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/model_lineage.py) | Real, in this repository |
| [The AI-BOM generator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ai_bom.py) | Real, in this repository |
| Snapshot records and AI-BOMs from real runs | Notional, would exist in a live system |

## How It Was Verified

- [The training data test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_training_data.py) builds two AI-BOMs, one model trained from scratch and one fine-tuned from it. Back queries reach the feed and release approval, and forward queries from the feed or one record reach both models. A model whose snapshot has no record is reported.
- [The AI-BOM test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_ai_bom.py) now writes a from-scratch AI-BOM and still refuses a named base model with no digest.
