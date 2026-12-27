# AI-4.12.1: Training Pipeline-as-Code Signing and Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.12](https://github.com/jessestarkey/Kestrel/issues/785) |
| Issue | [#786](https://github.com/jessestarkey/Kestrel/issues/786) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-14 (partial), SA-10 (partial) |

## What Was Done

Training pipelines use the Platform Team's signed templates, which the pipeline integrity guard verifies. The Azure Machine Learning job definitions are signed too.

After each merge to the default branch, [the definition script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_definition.py) writes the SHA-384 digest of every definition. Cosign signs that manifest with the dev/test key through Key Vault, the key Training Artifact Signing uses.

Before submission, the pipeline verifies the signature and every definition against the manifest. It refuses any override except a display name, experiment name, or request tag, checks the pins, and tags the job with its definition's digest.

## Artifacts

| Artifact | Kind |
|---|---|
| [The definition script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_definition.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_definition.py) | Real, in this repository |
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| The signed manifests and the verification logs | Notional, would exist in a live system |

## How It Was Verified

- The definition test passes 15 cases, including a changed, missing, or extra definition, a disallowed override, and a job with no digest tag.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) confirm the submit job verifies, checks overrides, and checks pins, in that order, before it submits.
