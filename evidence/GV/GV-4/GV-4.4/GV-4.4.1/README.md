# GV-4.4.1: Review Board Charter and Membership Definition

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-13, on the demo clock |
| Story | [GV-4.4](https://github.com/jessestarkey/Kestrel/issues/1432) |
| Issue | [#1433](https://github.com/jessestarkey/Kestrel/issues/1433) |
| Performed by | Ruth Castellanos, chief engineer |
| Approved by | Dana Whitfield, program manager |
| Controls supported | None of its own, since it charters the board that carries PM-11 for the review workflow |

## What Was Done

The program manager chartered the AI/ML Governance Review Board on 2027-12-13 by approving the charter's Section 4. Its standing members are named by position, each with a current holder. They are Ruth Castellanos as chair, Jordan Ellery as PMO ISSE, Mei Hartigan as privacy officer, Samuel Okafor as program legal counsel, and Ingrid Solberg as ML Team lead. Victor Alvarado, the foreign disclosure officer, joins any review of a use case whose output reaches a partner release. The sponsor of each use case joins its review.

The charter states the quorum, the turnaround at each tier, what the board decides, what it escalates, and what it may not decide. It now also states that residual risk the board will not resolve goes to the AO as a recommendation, through the Risk Acceptance Process.

## Artifacts

| Artifact | Kind |
|---|---|
| [AI/ML Governance Charter Section 4](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#4-aiml-governance-review-board), version 0.4 | Real, in this repository |
| [The board register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml), standing in for the board's Jira decision record | Real, in this repository. The Jira record is Notional. |
| [The board check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_board.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_board.py) | Real, in this repository |
| [Decision CCB-2027-059](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The board check passes on the register, and runs in the Validate infrastructure workflow on every change, with a check that the charter's roster matches the register. The register holds no decisions yet, so the test adds a sample with one decision of each kind, which passes, and twenty broken copies, which each fail for their own reason.
- The check fails if a standing position has no holder, if the chair is not the chief engineer the appointment register names, or if a turnaround differs from the charter's table.
