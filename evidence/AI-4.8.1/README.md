# AI-4.8.1: IaC Scanning Tool Integration for Training Infrastructure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.8](https://github.com/jessestarkey/Kestrel/issues/773) |
| Issue | [#774](https://github.com/jessestarkey/Kestrel/issues/774) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

Training infrastructure is scanned like all other infrastructure code, through the shared IaC scanning template and the plan policy gate. [The training rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/training.rego) add eight Conftest rules to every plan.

A [Gatekeeper rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies/templates/accelerator-scope.yaml) admits accelerator requests only in the experimentation workspaces' namespace. The restricted Pod Security Standard already refuses host device mounts.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training plan rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/training.rego) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/training_test.rego) | Real, in this repository |
| [The accelerator scope rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies/constraints/accelerator-scope.yaml) and its gator samples | Real, in this repository |

## How It Was Verified

- OPA's tests pass, 17 of them for the training rules.
- Gator's suite passes, with a GPU request outside the namespace refused and one inside admitted.
