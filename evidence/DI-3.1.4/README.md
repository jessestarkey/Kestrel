# DI-3.1.4: Infrastructure-as-Code (IaC) Templates

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DI-3.1](https://github.com/jessestarkey/Kestrel/issues/220) |
| Issue | [#224](https://github.com/jessestarkey/Kestrel/issues/224) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2(2) (partial) |

## What Was Done

The template mechanism is in place. The landing zone modules, the policy definitions, the plan rules, and the hardening role live in version control, and the repository is the authoritative baseline. An out-of-band change is reconciled back into the code, never the other way round.

Every change runs through the Validate infrastructure workflow. It checks formatting, validates both OpenTofu roots, and tests the plan rules. It also checks the policy files and the module inventory, and lints the hardening roles. OpenTofu encrypts state and plans before they reach the backend.

## Artifacts

| Artifact | Kind |
|---|---|
| [`infra/`](https://github.com/jessestarkey/Kestrel/blob/main/infra) and its [README](https://github.com/jessestarkey/Kestrel/blob/main/infra/README.md) | Real, in this repository |
| [The Validate infrastructure workflow](https://github.com/jessestarkey/Kestrel/blob/main/.github/workflows/validate.yml) and [its runs](https://github.com/jessestarkey/Kestrel/actions/workflows/validate.yml) | Real, in this repository |
| [CMP, Section 4, Baselines as code](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |

## How It Was Verified

- The workflow passes on the commit that added the templates.
