# AI-3.2.1: Experiment Metadata/Parameter Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-3.2](https://github.com/jessestarkey/Kestrel/issues/742) |
| Issue | [#743](https://github.com/jessestarkey/Kestrel/issues/743) |
| Performed by | Ingrid Solberg, ML Team lead, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2(2) (partial), SA-15 (partial) |

## What Was Done

Every training run now leaves a complete run record. Azure Machine Learning's MLflow tracking holds each job's hyperparameters and metrics. The signing job downloads the metrics and assembles a record with eighteen fields.

The record holds the code revision, the pipeline definition's digest, the image digest, the environment and dependency lock digests, every input dataset snapshot, the base model, the metrics, and who launched the run. The training entry point now records when the run started and ended.

This closes a gap. The AI-BOM job already expected `run-record.json`, but nothing produced it. A model without a complete record now cannot be signed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The run record script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/run_record.py) | Real, in this repository |
| [The training pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration) | Real, in this repository |
| Run records in the model registry | Notional, would exist in a live system |

## How It Was Verified

- [The run record test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_run_record.py) assembles a record and rejects each malformed field.
- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) fails if the register's fields differ from the script's, if the AI-BOM needs a field the record lacks, or if the signing job signs before assembling the record.
