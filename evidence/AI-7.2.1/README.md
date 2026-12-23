# AI-7.2.1: Retraining Dataset Content Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-7.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10 (partial) |

## What Was Done

Every retraining record is now validated against the schema of the model version it corrects before it joins a snapshot. The [retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml) holds one schema for the cloud detection corrections and one for the onboard model's federated updates. Each names its model version, its fields with their types and ranges, and the label vocabulary.

The [validator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_validate.py) rejects a record with every reason it fails, and never repairs one. A label outside the vocabulary, a box outside the frame, a missing field, an extra field, or another model version each rejects the record. A federated update must match the certified model's layer names, shapes, and type, with every value finite.

The retraining-validate job runs at the close of each retraining window. Its rejections are the control working, so they do not stop the screen that follows. A schema is rewritten in the same change that certifies a new model version, so one window never mixes two vocabularies.

Items to confirm on a live system:
- The label vocabulary and ranges against the first certified cloud detection model, which sets the schema's version.
- The tensor manifest the AI-BOM records for the onboard model, once it is certified.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), content validation section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_retraining.py) | Real, in this repository |
| [The validator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_validate.py) | Real, in this repository |
| [The retraining template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/retraining.gitlab-ci.yml), retraining-validate job | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration), retraining data integrity | Real, in this repository |
| Validation results from a live retraining window | Notional, produced once a model is fielded |

## How It Was Verified

- The script test admits a sound correction and a sound federated update, and rejects nine broken corrections and four broken updates, each for its own reason.
- The check fails a register that coerces records, a schema with no model version, a feedback format no schema validates, a repeated label, and an unknown field type.
