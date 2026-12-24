# AI-3.2.2: Reproducibility Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial) |

## What Was Done

The reproduction register sets which signed runs are re-executed. Every run bound for Certification to Field is reproduced before its review, and a 10% sample of the other signed runs each month. The sample is drawn by a keyed hash under a monthly Key Vault key, so nobody can predict it.

The reproduction script builds each job from ten run record fields alone, never from notes, a branch head, or a tag. It runs in its own experiment, tagged with the run it reproduces, so the sign job never reads it. The job sets the deterministic cuBLAS workspace and the hash seed from the run's seed input.

A record with no seed cannot be rebuilt, so the script refuses it as a tracking record defect. Today's run records hold the job's literal inputs, so each training definition must declare its seed as an input for its runs to qualify.

Each metric must land within 0.005 of the original, or 0.02 for loss. Different weights are reported but not failed, since GPU kernels may differ in the last bits. Any other divergence opens a finding for the ML Team due in 30 days, and holds the original's certification. No run has been reproduced yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reproduction register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/reproduction.yaml) | Real, in this repository |
| [The reproduction script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/reproduce.py) | Real, in this repository |
| [AISP Section 6, Reproduction](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration) | Real, in this repository |
| The monthly sampling key and the reproduction jobs | Notional, would exist in a live system |

## How It Was Verified

- [The script's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_reproduce.py) shows a repeatable monthly draw near 10%, every promotion-bound run drawn, a job built only from the record, and refusals of a record with no seed or an incomplete one.
- The same test shows divergence on a metric past its tolerance, an unnamed metric past the default, a missing metric, a different environment, and a different snapshot.
- [The reproduction check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_reproduction.py) holds the register to the run record schema and the AISP. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_reproduction.py) refuses 14 broken copies.
