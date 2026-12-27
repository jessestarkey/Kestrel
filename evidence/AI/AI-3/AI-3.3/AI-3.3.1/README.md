# AI-3.3.1: Reference Model Hashing/Signing at Experiment Checkpoint

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-3.3](https://github.com/jessestarkey/Kestrel/issues/745) |
| Issue | [#746](https://github.com/jessestarkey/Kestrel/issues/746) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(15) (partial) |

## What Was Done

A new promote job in the training template turns an experiment checkpoint into a reference model. A merge request names the experiment run, and a second ML engineer approves it. The job builds the reference record from the MLflow run and refuses an incomplete or self-approved one. It admits the checkpoint through the model intake, pushes it under the reference path, and signs it with the dev/test key.

The signature carries the reference flag, the run, the experiment, and the record's digest, and the record is attested beside it. Verification therefore shows which experiment produced the checkpoint. Only promoted checkpoints are signed, never every save.

## Artifacts

| Artifact | Kind |
|---|---|
| [The promote job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The reference record script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/reference_model.py) | Real, in this repository |
| Signed reference models in the registry | Notional, would exist in a live system |

## How It Was Verified

- [The reference record test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_reference_model.py) rejects eight broken records, such as a self-approved promotion and a snapshot named by path. The model integrity check fails a promote job that signs without any listed annotation.
