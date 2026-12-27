# GV-4.1.3: Inventory Periodic Review and Reassessment

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-11, on the demo clock |
| Story | [GV-4.1](https://github.com/jessestarkey/Kestrel/issues/1419) |
| Issue | [#1422](https://github.com/jessestarkey/Kestrel/issues/1422) |
| Performed by | PMO ISSE |
| Approved by | Ruth Castellanos, chief engineer |
| Controls supported | PM-5 (partial), RA-3 (partial) |

## What Was Done

Each use case records the date it was last assessed. A High use case is reassessed within 6 months and any other within a year, and a change to its purpose, data, autonomy, or users triggers reassessment sooner. A retired use case keeps its date and reason and loses its model links. The quarterly review, with its discovery sweep, is a recurring board issue, the first due 2028-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [AI/ML Governance Charter Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#1-aiml-use-case-inventory-and-risk-tiering), version 0.3 | Real, in this repository |
| [The use case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml), standing in for the inventory's Jira project | Real, in this repository. The Jira project is Notional. |
| [The inventory check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check.py) | Real, in this repository |
| The quarterly review's recurring cycle in [recurring.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |

## How It Was Verified

- The inventory check passes, and runs in the Validate infrastructure workflow on every change, with a check that the charter's table matches the register. Its test runs the real inventory and two sound variants, which pass, and twenty-three broken copies, which each fail for their own reason.
- The check fails when a reassessment is overdue or an assessment is dated after the demo clock. It also fails when a retired use case keeps model links, or when the last sweep is more than a quarter old.
