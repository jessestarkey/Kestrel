# AI-2.1.3: Poisoned Sample Quarantine and Retraining Trigger

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(5) (partial) |

## What Was Done

A held sample moves to the quarantine prefix, and the snapshot job refuses any listing that still holds one, so no run can train on it. The Data Team lead adjudicates each with the ML Team lead as cleared, poisoned, or mislabeled, and only a cleared sample returns.

A sample confirmed poisoned opens runbook AR-01, and the backtrace job walks the lineage record forward to list every snapshot and model the sample reached, including models already serving. The ML Team lead and the PMO ISSE decide for each model whether to retrain, retire, or keep it with a reason.

The poisoning register records each adjudication and retraining decision, and the check refuses an incomplete one or one dated after the clock.

Items to confirm on a live system:
- The quarantine prefix's grants on StorageGRID, owned by the Data Team, when the training zone is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The poisoning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poisoning.yaml) | Real, in this repository |
| [The poisoning screen and backtrace](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poison_screen.py) | Real, in this repository |
| [The snapshot script](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/snapshot.py) | Real, in this repository |
| Adjudication records and retraining decisions | Notional, would exist in a live system |

## How It Was Verified

- [The screen test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_poison_screen.py) shows a cleared sample returns, a poisoned one is dropped, and the backtrace finds the model that trained on it.
- [The training data test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_training_data.py) rejects a quarantine missing the mislabeled outcome, a runbook that does not exist, an adjudication after the clock, and a retraining decision naming no model.
