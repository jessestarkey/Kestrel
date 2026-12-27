# AI-4.4.2: Training Code Rule/Ruleset Tuning and False-Positive Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.4](https://github.com/jessestarkey/Kestrel/issues/761) |
| Issue | [#763](https://github.com/jessestarkey/Kestrel/issues/763) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15(7) (partial) |

## What Was Done

[The training ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/training/sast-ruleset.toml) passes the combined rules file to both analyzers. [the training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) marks ten rules strict: the coding standard's deserialization, subprocess, and code execution rules, plus every training rule. Each is reported at ERROR, so the approval policy holds the merge.

No generic rule is turned off yet. As with the program's own SAST baseline, tuning waits for a quarter of real findings, so a rule is removed on evidence rather than expectation.

The quarterly review then records each disabled rule and accepted finding with its reason, an ISSO's approval, and a review date. A strict rule can never be tuned out, which the check enforces.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/training/sast-ruleset.toml) and [its build](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/training/build.py) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |
| The first quarterly tuning review and its findings | Notional, would exist in a live system |

## How It Was Verified

- The ruleset build's check confirms the ruleset and rules file match their sources.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) reject a training rule left out of the strict list, a strict rule tuned out, a tuning entry with no approver, and a yearly review.
