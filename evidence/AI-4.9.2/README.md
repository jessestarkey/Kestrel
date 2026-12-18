# AI-4.9.2: Training Pipeline Crash/Finding Triage and Remediation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.9](https://github.com/jessestarkey/Kestrel/issues/776) |
| Issue | [#778](https://github.com/jessestarkey/Kestrel/issues/778) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since it supports Training Pipeline Fuzz Testing Tool Integration |

## What Was Done

Each crash, hang, or sanitizer report is triaged in [the fuzz findings register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/fuzz/findings.yaml) with its reproducing input by digest. The triage records whether an approved source could deliver the input, and judges exploitability before priority.

Priority follows the triage table. An input an approved source could deliver that corrupts memory is critical, due in 14 days. One no approved source could deliver is moderate at most, and a hang is low.

A finding closes as an upstream report plus a local mitigation, usually a format restriction or a check before the parse. Nothing has been triaged yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fuzz findings register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/fuzz/findings.yaml) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) pass three sound sample findings. They reject a finding with no reproducer, an unreachable input rated high, a critical finding due in 60 days, and a closed finding with no mitigation.
