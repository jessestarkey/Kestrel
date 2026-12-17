# AI-4.8.2: Misconfiguration Policy Baseline and Gating

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | CM-6(1) (partial) |

## What Was Done

AISP Section 6 now lists the nine training rules. They cover public node addresses, local and SSH access, notebook endpoints, anonymous reads, store-wide data roles, and accelerator taints and scheduling. A plan that breaks one is not applied.

An accepted deviation names its rule, resource, reason, compensating measures, approver, and an expiry no more than 180 days after approval. The policy exception register reads the deviations in place, so the common notice and end checks apply. None is accepted today.

The ML Team reviews the rules and any deviation each quarter.

## Artifacts

| Artifact | Kind |
|---|---|
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration) and the rules in [the training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| The register entry in [the policy exception register](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) fail a plan rule with no deny or test, a rule AISP Section 6 omits, another accelerator namespace, and a deviation with no expiry or one a year long.
- The policy exception check reads the new register and passes.
