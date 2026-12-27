# AI-1.6.2: Robustness Acceptance Criteria and Testing Scope Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-1.6](https://github.com/jessestarkey/Kestrel/issues/712) |
| Issue | [#714](https://github.com/jessestarkey/Kestrel/issues/714) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15(1) (partial) |

## What Was Done

The register now holds the threshold table per assurance level, each class's applicability by model origin, and the suite floor. The check computes each suite's minimum as the floor or three divided by the target failure rate, whichever is larger, and confirms the AISP's worked AL 4 example of 1,500 attempts.

Every class that does not apply to a use case is recorded with its rationale, the PMO ISSE's signature, and a route to the red team exercise. Seven records cover the 26 cases, such as jailbreak for the detection models, which take no instructions. Each use case's AI Cyber T&E Plan is written under this register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/wiki/AI-ML-Security-Plan.md) | Real, in this repository |
| The PMO ISSE signatures on the not-applicable rationales | Notional, would exist in a live system |

## How It Was Verified

- The check fails a threshold that differs from the AISP's table, a target looser than its minimum, or a level looser than the one below. It also fails a class with no signed rationale, and an applicable class recorded as not applicable. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_robustness.py) proves each.
