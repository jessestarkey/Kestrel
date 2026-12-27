# AI-4.7.2: Scan-Gate Enforcement Before Training/Serving Pipeline Ingestion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.7](https://github.com/jessestarkey/Kestrel/issues/770) |
| Issue | [#772](https://github.com/jessestarkey/Kestrel/issues/772) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10(5) (partial) |

## What Was Done

Both entrances refuse a model without the intake's scan attestation. The training submit job verifies the attestation of a job's starting checkpoint before it submits, and the job gate refuses a starting checkpoint that is not named by digest.

[The serving entrance template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/model-admission.gitlab-ci.yml) gives every serving deployment a `.model-admit` job. It refuses a model named by tag, one with no scan attestation, and one whose signature does not carry the run the deployment names.

Refusal is the default. A needed format outside the approved list is a recorded decision in the register, with its approver, and none is approved today.

Items to confirm on a live system:
- Each serving deployment pipeline extends `.model-admit` when the serving platform is built, owned by the ML Team, with Model Serving.

## Artifacts

| Artifact | Kind |
|---|---|
| [The serving entrance template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/model-admission.gitlab-ci.yml) | Real, in this repository |
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml), its submit job | Real, in this repository |
| [The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_job_gate.py) | Real, in this repository |

## How It Was Verified

- The training check's test rejects approving pickle, another attestation type, and a format decision with no approver.
- The job gate test refuses a starting checkpoint not named by digest.
