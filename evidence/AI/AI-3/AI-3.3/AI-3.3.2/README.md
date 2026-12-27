# AI-3.3.2: Reference Model Integrity Verification Before Promotion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-3.3](https://github.com/jessestarkey/Kestrel/issues/745) |
| Issue | [#747](https://github.com/jessestarkey/Kestrel/issues/747) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-14 (partial), SI-7(15) (partial) |

## What Was Done

The training submit job now runs a base gate before it submits a run that starts from a checkpoint. The gate admits the checkpoint only when its scan attestation verifies and a single origin is proven. The three origins are an external checkpoint with verified provenance, a signed reference model, or a signed training run. Refusal is the default, so a missing, invalid, or unrecognized signature stops the run.

Externally obtained checkpoints go through Model Provenance and Integrity Verification rather than an exception. The signed definition declares the base's file digests, and the entry point checks the mounted files against them before the job's code loads them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The base gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/base_gate.py) | Real, in this repository |
| [The submit job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| Refused submissions in the pipeline log | Notional, would exist in a live system |

## How It Was Verified

- [The base gate test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_base_gate.py) admits each of the three origins and refuses 13 broken cases, such as a reference signature without its record, a signature for another run, and two origins at once.
