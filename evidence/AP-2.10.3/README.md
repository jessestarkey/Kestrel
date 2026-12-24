# AP-2.10.3: AI-Assisted Adversarial Analysis Generation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-06-22, on the demo clock |
| Story | [AP-2.10](https://github.com/jessestarkey/Kestrel/issues/539) |
| Issue | [#542](https://github.com/jessestarkey/Kestrel/issues/542) |
| Performed by | Kendra Voss, ISSO, with Owen Pritchard, Platform Team |
| Approved by | [CCB-2027-187](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The assigned reviewer of a high-risk merge request may start the coding agent's analyze-change task. It sends the complete change set and the matched criteria through the AI gateway as the coding-agent principal.

The answer is a list of numbered leads, and each must cite a matched criterion and a changed line. A lead that cites anything else is dropped and counted, and only the reviewer sees the rest, marked as input rather than the review.

The review note now says whether the reviewer read the analysis. When it was read, the merge holds until each matched criterion has an attempt that cites no AI lead, so a review made only of agent leads fails.

The assistant is a second AIUC-007 scope, with prompt PRM-006, and it is not in use until the board decides. Reviewing unaided is both the fallback and the default.

Items to confirm on a live system:
- That the service reads the change set with the reviewer's own GitLab session.
- That the Security Team draws the quarterly sample once the assistant enters use.

## Artifacts

| Artifact | Kind |
|---|---|
| [The analysis logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/adversarial_analysis.py) | Real, in this repository |
| [The review criteria and record](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/adversarial-review.yaml) | Real, in this repository |
| [The review gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/adversarial_scope.py) | Real, in this repository |
| [The gate test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_adversarial_scope.py) | Real, in this repository |
| [The task test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_security_tasks.py) | Real, in this repository |
| [The prompt, PRM-006](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/adversarial-analysis.md) | Real, in this repository |
| [ASP Section 4, AI analysis](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#4-adversarial-code-review) | Real, in this repository |

## How It Was Verified

- The task test keeps only the lead that cites a matched criterion and a changed line, and counts the three it drops.
- The gate test passes a review that read the analysis and also attempted each criterion independently.
- The gate test holds a review made only of AI leads, and one whose AI analysis line has an unknown value.
