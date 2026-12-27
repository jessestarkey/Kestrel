# GV-4.4.2: Use-Case Review/Approval Workflow

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-13, on the demo clock |
| Story | [GV-4.4](https://github.com/jessestarkey/Kestrel/issues/1432) |
| Issue | [#1434](https://github.com/jessestarkey/Kestrel/issues/1434) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Dana Whitfield, program manager |
| Controls supported | PM-11 (partial) |

## What Was Done

Each tier follows its own path. A Low use case gets a desk review by the PMO ISSE within 5 business days, who may send it to the full board. The full board decides a Moderate or High use case within 10 business days, a High one with its threat model in hand. Every decision is approved, approved with conditions, or rejected, and comes before any corpus is assembled or engineering starts. A condition names its owner and due date, and a rejection states its basis and the route back.

The inventory now marks the one use case whose output reaches a partner release, imagery sanitizing, so its review includes the foreign disclosure officer. No decisions are recorded yet, because use cases reach the board through AI use case intake, which follows.

## Artifacts

| Artifact | Kind |
|---|---|
| [AI/ML Governance Charter Section 4](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#4-aiml-governance-review-board), version 0.4 | Real, in this repository |
| [The board register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml), standing in for the board's Jira decision record | Real, in this repository. The Jira record is Notional. |
| [The use case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml), with its partner-release flag | Real, in this repository |
| [The board check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_board.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_board.py) | Real, in this repository |

## How It Was Verified

- The board check passes on the register, and runs in the Validate infrastructure workflow on every change, with a check that the charter's roster matches the register. The register holds no decisions yet, so the test adds a sample with one decision of each kind, which passes, and twenty broken copies, which each fail for their own reason.
- The check fails when a decision follows the wrong path for its tier, misses its turnaround in business days, lacks quorum, or reviews a partner-release use case without the foreign disclosure officer. It also fails when a condition lacks its owner or due date, or a rejection lacks its basis or route back.
