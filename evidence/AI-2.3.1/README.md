# AI-2.3.1: PII Detection and Redaction/Anonymization in Training Data

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-19 (partial), SI-19(4) (partial), SI-19(6) (partial) |

## What Was Done

The training privacy register applies the privacy baseline to training data and sets no technique of its own. Each kind of training record maps to a baseline category, and the apply step runs that category's technique before the record's first copy into the training tiers.

Annotation and correction text passes through Presidio with the same settings the release gate uses. Until the person-detection model is certified in Phase 3, a Data Team reviewer blurs or crops people in imagery, except for the task that must learn to find people. Each snapshot object records the technique it received, and the snapshot job refuses an object with none.

Three residual risks the techniques do not reach go to the ISSM as risk acceptance requests, rather than being reported as covered. Differential privacy is not applied, since the baseline sets no parameters for it today.

Items to confirm on a live system:
- Presidio's recall on real annotation text, owned by the Data Team, on the first Phase 2 batch.
- The three risk acceptance requests, owned by the ISSM, once the ISSM scores them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training privacy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/training.yaml) | Real, in this repository |
| [The training privacy script](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/training.py) | Real, in this repository |
| [The privacy baseline](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/requirements.yaml) | Real, in this repository |
| Reviewer records for imagery | Notional, would exist in a live system |

## How It Was Verified

- [The training privacy test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_training.py) shows text loses its personal fields, imagery with no review record is refused, the person task keeps its frames, and each record gets its technique note.
- `training.py check` holds the register to the baseline, the storage baselines, and the clock, and its test rejects each broken copy.
