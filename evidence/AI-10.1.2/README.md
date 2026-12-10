# AI-10.1.2: AISP Review and Approval

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-17, on the demo clock |
| Story | [AI-10.1](https://github.com/jessestarkey/Kestrel/issues/956) |
| Issue | [#958](https://github.com/jessestarkey/Kestrel/issues/958) |
| Performed by | Marcus Oyelaran, ISSM, and the AI/ML Governance Review Board |
| Approved by | The Configuration Control Board, chaired by Ruth Castellanos, chief engineer |
| Controls supported | None of its own, beyond the outcome's |

## What Was Done

The ISSM and the review board reviewed the plan, and the Configuration Control Board approved version 1.0 on 2027-12-17. Dana Whitfield, the program manager, approved the Section 3 thresholds as System Owner, since no published authority sets them. The approval names Teresa Quinlan as the government AI test lead.

Approval fixed the plan's distribution and modification rights. The plan is CUI and goes only to its listed recipients, and to the AO and the SCA on request. The ML Team lead maintains it, the PMO ISSE alone edits Section 3, and every change after approval returns to the Configuration Control Board.

The board then held its first meeting the same day and decided all seven use cases against the approved plan. Each approval carries the finished threat model as a condition, and the High use cases carry the plan's own requirements, such as the recall floor and the OT-adjacent assessment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI/ML Security Plan](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan), version 1.0 | Real, in this repository |
| [Decision CCB-2027-061](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [The board's decision register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml), with its first seven decisions | Real, in this repository. The Jira decision record is Notional. |

## How It Was Verified

- The Home check confirms the plan's version on the wiki's Home page matches the plan itself.
- The board check confirms every decision met quorum, came within its turnaround, and carries the threat model condition, with the foreign disclosure officer present for imagery sanitizing.
