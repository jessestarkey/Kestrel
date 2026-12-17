# AI-4.6.1: AI Framework/Library Dependency Scanning Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | RA-5 (partial) |

## What Was Done

Training repositories include the shared dependency review and container scanning templates. They scan the resolved lock file on each merge request and the built training image by digest, so transitive packages and native libraries are covered.

Xray rescans each training image daily against new advisories. Frameworks, tokenizers, and accelerator toolkits come only through Artifactory's mirrors.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |
| The scan results on the first training images | Notional, would exist in a live system |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) fail when the template stops including any shared scanning template.
