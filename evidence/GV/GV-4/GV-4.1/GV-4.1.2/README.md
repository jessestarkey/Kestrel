# GV-4.1.2: Risk Tiering Methodology and Criteria Definition

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-11, on the demo clock |
| Story | [GV-4.1](https://github.com/jessestarkey/Kestrel/issues/1419) |
| Issue | [#1421](https://github.com/jessestarkey/Kestrel/issues/1421) |
| Performed by | PMO ISSE |
| Approved by | Ruth Castellanos, chief engineer |
| Controls supported | RA-3 (partial), PM-11 (partial) |

## What Was Done

The charter's tier criteria were revised and approved. A use case is High when it can affect a flight, an aircraft, or a release to partners, when it acts without a person approving each action, or when no person reviews its mission output. It is Moderate when a person reviews its mission output or approves each change it proposes. Handling personal information or partner or vendor data, or being callable by partners or other agents, makes a use case at least Moderate. Each tier sets the review path, the testing assurance level, and how often it is reassessed.

The earlier criteria counted any ability to act as High, which contradicted the coding agent's Moderate tier, since a developer approves every merge request it opens. All seven use cases keep their tiers under the revised criteria.

## Artifacts

| Artifact | Kind |
|---|---|
| [AI/ML Governance Charter Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#1-aiml-use-case-inventory-and-risk-tiering), version 0.3 | Real, in this repository |
| [The use case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml), standing in for the inventory's Jira project | Real, in this repository. The Jira project is Notional. |
| [The inventory check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check.py) | Real, in this repository |
| [Decision CCB-2027-058](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The inventory check passes, and runs in the Validate infrastructure workflow on every change, with a check that the charter's table matches the register. Its test runs the real inventory and two sound variants, which pass, and twenty-three broken copies, which each fail for their own reason.
- The check derives each tier from the use case's recorded answers and fails if the recorded tier differs. The test covers an agent acting alone, unreviewed mission output, partner reach, and personal information, each left at too low a tier.
