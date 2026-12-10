# GV-4.4.3: Review Board Decision Tracking and Escalation

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-13, on the demo clock |
| Story | [GV-4.4](https://github.com/jessestarkey/Kestrel/issues/1432) |
| Issue | [#1435](https://github.com/jessestarkey/Kestrel/issues/1435) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Dana Whitfield, program manager |
| Controls supported | None of its own, since it records the decisions behind the PM-11 claim |

## What Was Done

Every decision is recorded against its use case with its tier, who was present, its outcome, and its conditions and their owners. A decision is never edited, and a changed outcome is a new decision naming the one it replaces. The PMO ISSE verifies each condition closed, with its evidence, at Certification to Field. A condition still open past its due date, a disputed decision, or a condition a team will not accept goes to the steering committee.

## Artifacts

| Artifact | Kind |
|---|---|
| [AI/ML Governance Charter Section 4](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#4-aiml-governance-review-board), version 0.4 | Real, in this repository |
| [The board register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml), standing in for the board's Jira decision record | Real, in this repository. The Jira record is Notional. |
| [The board check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_board.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_board.py) | Real, in this repository |

## How It Was Verified

- The board check passes on the register, and runs in the Validate infrastructure workflow on every change, with a check that the charter's roster matches the register. The register holds no decisions yet, so the test adds a sample with one decision of each kind, which passes, and twenty broken copies, which each fail for their own reason.
- The check fails when a decision's tier differs from the inventory's, or when the inventory marks a use case approved without a decision approving it. It also fails when a use case is certified before every condition closed with evidence, or when an overdue condition was never escalated.
