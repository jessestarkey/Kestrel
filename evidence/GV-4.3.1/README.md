# GV-4.3.1: Responsible AI Policy Development

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.3](https://github.com/jessestarkey/Kestrel/issues/1428) |
| Issue | [#1429](https://github.com/jessestarkey/Kestrel/issues/1429) |
| Performed by | Ruth Castellanos, chief engineer, with the mission leads, program counsel, and the privacy officer |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The responsible AI policy adopts the DoD AI ethical principles and turns them into eleven commitments a reviewer can apply. Each commitment states a test that could reject a specific proposal. Fairness is held by a firm limit: no model decides anything about an individual person, so a use case whose output names, scores, or ranks a person is rejected.

The policy was drafted with the mission leads, program counsel, and the privacy officer, and approved through Policy Lifecycle Management. It is published as AI/ML Governance Charter Section 3. The board now judges each use case against it as well as against the AISP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The responsible AI policy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/principles.yaml) | Real, in this repository |
| [AI/ML Governance Charter Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#3-responsible-ai-policy-and-principles) | Real, in this repository |

## How It Was Verified

- [The principles check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_principles.py) fails when a DoD principle has no commitment, when fairness lacks a population and measure, or when a commitment has no test. It also fails when the policy is overdue for review. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_principles.py) breaks each rule.
