# AI-4.9.1: Training Pipeline Fuzz Testing Tool Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | SA-11(8) (partial) |

## What Was Done

[the training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) names five fuzz targets: each payload vendor's raw formats, federated updates, IL6 releases, and checkpoints entering as starting points. Each target fuzzes the harness the pipeline actually calls.

Python loaders run under Atheris, libFuzzer's engine for Python, and native decoders run under libFuzzer and AFL++ with sanitizer builds. Each harness runs on every change to the code it covers and nightly for four hours.

The harnesses start running as each loader is built, since the loaders wait on the training clusters.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |
| The harnesses, their corpora, and the sanitizer builds | Notional, would exist in a live system |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) fail a target with no engine or a loader in an unregistered repository.
