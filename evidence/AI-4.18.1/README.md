# AI-4.18.1: Hyperparameter Change Detection and Baseline Diffing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.18](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

Each pipeline keeps a hyperparameter baseline under its definitions directory, so the signed manifest covers it. The job gate refuses a job that does not pass the baseline to the entry point.

The entry point captures the values the run actually uses, from its arguments and environment, and diffs them against the baseline before training starts. The diff goes into the run record, which refuses a run with no diff.

Items to confirm on a live system:
- Each pipeline's first baseline, owned by the ML Team, when its pipeline is built in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hyperparameter script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/hyperparameters.py) | Real, in this repository |
| [The training entry point](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_entrypoint.py) | Real, in this repository |
| [The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py) | Real, in this repository |
| [The run record](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/run_record.py) | Real, in this repository |
| Per-pipeline hyperparameter baselines | Notional, would exist in a live system |

## How It Was Verified

- [The hyperparameter test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_hyperparameters.py) shows the capture reads both argument forms and environment values, and the entry point records the diff.
- [The job gate test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_job_gate.py) rejects a job with no baseline or one from outside the repository, and [the run record test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_run_record.py) rejects a record with no diff.
