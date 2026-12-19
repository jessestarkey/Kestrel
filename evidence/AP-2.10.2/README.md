# AP-2.10.2: High-Risk Change Identification Criteria

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM Marcus Oyelaran), with the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(4) (full), the body of code it applies to |

## What Was Done

The ISSM and the PMO ISSE set six criteria for a high-risk change: authentication and sessions, cryptography, partner release logic, the code that keeps payload vendor A and B data apart, any tool an AI agent can call, and a new trust boundary or parser of untrusted input. Each names the paths it covers and the patterns in added lines that also meet it.

The paths form a required CODEOWNERS section, so GitLab holds every matching merge request for an adversarial reviewer. The patterns catch a high-risk change outside those paths. The criteria are reviewed each year against the threat models and the findings, with the first review due 2029-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The criteria](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/adversarial-review.yaml) | Real, in this repository |
| [CODEOWNERS](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS), the Adversarial review section | Real, in this repository |
| [The CODEOWNERS check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check.py), which leaves this section to the review check | Real, in this repository |
| The annual criteria review's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The review check confirms every criterion has paths and a reason, its paths appear in the CODEOWNERS section, and the next review falls within a year of the clock.
- Its test rejects a criterion with no paths, a path missing from CODEOWNERS, and an overdue review date.
