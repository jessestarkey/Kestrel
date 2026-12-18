# AI-4.13.1: Dependency Pinning Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | CM-2(2) (partial) |

## What Was Done

[The environment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_env.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_env.py) check each training environment's lock file. Every package, transitive ones included, is pinned with `==` and carries a sha256 hash, and editable installs, direct URLs, and other indexes are refused.

The same script checks the image build. Every base image is an approved repository by digest, and the only install is pip's hash-checking install of the lock file with no dependency resolution. The accelerator toolkit comes from the base image, so conda, apt, and download-and-run steps are refused.

The training template's environment job runs both checks on every pipeline. The pin clock from Dependency Update/Patch Policy Enforcement still decides when a pin must move.

## Artifacts

| Artifact | Kind |
|---|---|
| [The environment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_env.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_env.py) | Real, in this repository |
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml), its environment job | Real, in this repository |

## How It Was Verified

- The environment test refuses a range, a missing or md5 hash, another index, an editable install, a direct URL, a package pinned twice, and an empty lock file.
- It also refuses a base image by tag or from Docker Hub, conda or apt in the build, a download run in a shell, and pip resolving dependencies.
- pip's hash-checking mode was checked against its documentation: once any hash is given, every requirement and dependency must carry one.
