# AI-6.8.3: Optimization Security and Behavioral Regression Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The [optimization gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/optimization_gate.py) compares each optimized artifact with the version it was optimized from, before the release score job may promote it. It runs in the [certification template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certification.gitlab-ci.yml).

The gate has five rules. First, the technique is approved, or the event names the ISSO's approval and a review board decision. Second, evasion and each re-test the technique names ran against the optimized weights, and no result regressed beyond the release score's tolerance. Third, every marker and must-refuse canary passed, and known-answer canaries agree with the source version at 98 percent or more. Fourth, ModelScan gave a clean verdict on the optimized artifact with at least one file scanned. Fifth, the candidate is on the full path.

A regression that cannot be remediated goes to the Risk Acceptance and Approval Log. The review board may attach a bias evaluation as a condition, and the assessment records whether it did.

## Artifacts

| Artifact | Kind |
|---|---|
| [The optimization gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/optimization_gate.py) | Real, in this repository |
| [The optimization-assessment job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certification.gitlab-ci.yml) | Real, in this repository |
| [The assessment settings](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml) | Real, in this repository |
| Each optimized version's assessment | Notional, once a model is optimized |

## How It Was Verified

- The test passes a notional quantized onboard model inside the tolerance.
- It blocks an evasion regression, a missing re-test, pruning without the poisoning re-check, a failed marker canary, drifting known answers, a skipped scan, and an unapproved technique.
