# AI-7.2.2: Retraining Data Poisoning Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-7.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

At the close of each retraining window, the [retraining screen](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_screen.py) compares the admitted set with the training profile of the model version it would retrain. The profile is written once per certified version, from the snapshot that version was fitted on.

The screen looks for three signatures. First, a class whose share grew more than 0.10, or a feature whose population stability index over its training deciles passes 0.25. Second, near-duplicate clusters and dominant submitters, judged by the poisoning screen itself. Third, a record more than four standard deviations from its own label's training mean.

The result has the poisoning screen's form, so `poison_screen.py mark` holds every flagged record out of the cycle's snapshot. The quarantine and adjudication of AI-2.1.3 then apply unchanged. Genuine drift gives the same signal, so each held cluster is adjudicated with the model's drift finding.

Items to confirm on a live system:
- The 0.25 and 0.10 thresholds and the four standard deviations against the first retraining windows, once a model is fielded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), poisoning screen section | Real, in this repository |
| [The retraining screen](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_screen.py), which reuses [the poisoning screen](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poison_screen.py) | Real, in this repository |
| [The retraining template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/retraining.gitlab-ci.yml), retraining-screen job | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration), retraining data integrity | Real, in this repository |
| Screen results and adjudications from a live retraining window | Notional, produced once a model is fielded |

## How It Was Verified

- The script test passes a set matching its profile. It holds a grown class, a filled decile, a record unusual for its label, and a near-duplicate cluster, and holds whole a set for another model version or one the screen missed.
- A profile built from training records passes those same records.
- The check fails a screen looser than the poisoning screen, one with its own quarantine, one not adjudicated with drift, and one run monthly rather than at each window's close.
