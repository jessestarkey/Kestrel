# GV-4.6.2: Governance-Level Risk Assessment Findings Escalation and Remediation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (chief engineer), with the ML Team lead as finding owner |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The same register records each AI supplier finding with its source, severity, treatment, owner, and target date. Six findings came from model selection, label integrity, and the vendor API terms.

Four closed on compensating controls, such as pinned model versions and the manual procedure each use case keeps. The payload vendors' unverified reference labels wait on a supplier fix. The foundation models' undisclosed training corpora is an accepted residual, which stays open until the Risk Acceptance Process decides it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI supplier register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_vendor_risk.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_vendor_risk.py) | Real, in this repository |
| [The AI/ML Governance Charter](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter), Section 6 | Real, in this repository |
| Each finding's Jira issue | Notional |

## How It Was Verified

- The check fails when a severity is not Section 1's rating of its scores, or a treatment is not one of the four.
- It fails when an accepted residual is closed before its acceptance is granted, or a closed finding names no control.
