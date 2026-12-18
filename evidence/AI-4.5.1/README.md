# AI-4.5.1: Secret Scanning Tool Integration Into Training Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.5](https://github.com/jessestarkey/Kestrel/issues/764) |
| Issue | [#765](https://github.com/jessestarkey/Kestrel/issues/765) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

Training repositories get the program's secret scanning at all four points: the pre-commit hook, push protection, the pipeline, and the weekly history scan. Gitleaks scans notebook files as text, so a token printed into an output cell is found.

Gitleaks' default rules already cover Hugging Face tokens and the cloud vendors' keys, but not the other ML formats KESTREL uses. [The program rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitleaks.toml) now add Weights and Biases keys, MLflow tokens, storage account keys, and S3-style secret keys for lakeFS and StorageGRID. Each has a sample it must find and a line it must pass.

## Artifacts

| Artifact | Kind |
|---|---|
| [The program rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitleaks.toml), [the pipeline ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/secret-detection-ruleset.toml), and [the samples](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/settings.yaml) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |

## How It Was Verified

- [The secret scanning check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) runs each of its eight rules against its samples, and its test rejects 19 broken settings.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) reject an ML secret rule with no Gitleaks rule or sample.
