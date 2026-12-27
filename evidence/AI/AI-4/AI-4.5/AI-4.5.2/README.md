# AI-4.5.2: Training Repository Historical Scan and Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.5](https://github.com/jessestarkey/Kestrel/issues/764) |
| Issue | [#766](https://github.com/jessestarkey/Kestrel/issues/766) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since it supports Secret Scanning Tool Integration Into Training Pipeline |

## What Was Done

This repository, standing in for the training repositories, was swept across its full history with Gitleaks v8.24.2 and the program rules, including the new ML rules. The sweep covered 287 commits.

The ML rules matched nothing. Two matches came from other rules, both test values added after the first sweep, and the Security Team adjudicated both false positives. A mocked OpenTofu test's build password went into the allowlist by exact value.

The other match is a made-up token the secret detection test uses to prove an unallowlisted sample is reported. It is kept out of the allowlist so the test can report it.

Each training repository is swept the week it is created and after any force push. A credential found is rotated first, revoked second, and removed from history last.

## Artifacts

| Artifact | Kind |
|---|---|
| The sweep record in [the training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| The allowlist in [the program rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitleaks.toml) | Real, in this repository |
| The sweep of each training repository at onboarding | Notional, would exist in a live system |

## How It Was Verified

- The sweep ran in the gitleaks container over a clone of this repository at commit 9fe01d57.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) fail a sweep that skipped notebooks, a finding with no verdict, and a real credential not rotated.
