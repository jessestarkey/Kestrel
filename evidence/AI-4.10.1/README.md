# AI-4.10.1: Pipeline API/Interface Security Test Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(6) (partial) |

## What Was Done

The training platform's control plane is tested on each platform upgrade rather than each program release, since KESTREL does not change the platform's code. The platform test template runs GitLab API Fuzzing with the Medium-20 profile against the ML Dev/Test workspace.

The fuzzing works from the Azure Machine Learning schema, trimmed to job submission, run metadata retrieval, dataset mounts, and model registration. The runner's Entra token is renewed every five minutes through the overrides command.

Items to confirm on a live system:
- The trimmed schema and a first fuzzing run against the live workspace, owned by the ML Team, at the first platform upgrade after the workspace is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The platform test template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training-platform.gitlab-ci.yml) | Real, in this repository |
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| The trimmed Azure Machine Learning schema and the fuzzing report | Notional, would exist in a live system |

## How It Was Verified

- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) requires the template to include API Fuzzing with the register's profile and to run on a platform upgrade. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) rejects a profile the template does not run.
- GitLab facts come from its documentation: the API Fuzzing template's job is apifuzzer_fuzz in the fuzz stage, and it reads FUZZAPI_OPENAPI, FUZZAPI_TARGET_URL, FUZZAPI_PROFILE, and the overrides variables.
