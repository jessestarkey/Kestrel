# AI-4.15.2: AI-BOM Storage and Distribution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.15](https://github.com/jessestarkey/Kestrel/issues/794) |
| Issue | [#796](https://github.com/jessestarkey/Kestrel/issues/796) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial) |

## What Was Done

Each AI-BOM is attested with Cosign to the model's artifact in the model registry, keyed to its digest. Serving, validation, and assessment read it without access to the training platform.

The AI-BOM script's affected mode lists every model built on a given snapshot, base model, or package version, so a compromised input can be traced.

Items to confirm on a live system:
- The attestation is stored and verified against a model artifact in Artifactory, owned by the ML Team, by 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| The attest step in [the training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| The attestations on the first models | Notional, would exist in a live system |

## How It Was Verified

- The AI-BOM test's affected cases find models by snapshot, base model, and package version, and ignore other versions.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) confirm the job attests to the model by digest.
