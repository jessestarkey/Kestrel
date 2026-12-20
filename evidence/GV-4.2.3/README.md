# GV-4.2.3: Assessment Review, Distribution, and Consumption

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.2](https://github.com/jessestarkey/Kestrel/issues/1424) |
| Issue | [#1427](https://github.com/jessestarkey/Kestrel/issues/1427) |
| Performed by | Jordan Ellery, PMO ISSE, with Priya Raman, ISSO, and the AI/ML Governance Review Board |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

Priya Raman reviewed the assessment as ISSO, and the AI/ML Governance Review Board accepted it as decision AIRB-2028-003. The board's record names the members present and the assessment file.

The ranking went to three consumers. Risk Appetite and Tolerance Definition takes it through its threat-picture trigger. AI Threat Modeling and Red Teaming takes it as a priority weighting, now stated in AISP Section 4, without reducing any use case's scope. Authorization Package Compilation links the assessment into the AO's package.

## Artifacts

| Artifact | Kind |
|---|---|
| [The board decision AIRB-2028-003](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml) | Real, in this repository |
| [AISP Section 4, priority weighting](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#4-ai-threat-modeling-and-abuse-scenarios) | Real, in this repository |
| [AI/ML Governance Charter Section 2](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#2-program-level-ai-threat-assessment) | Real, in this repository |

## How It Was Verified

- [The assessment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/ai_assessment.py) fails when the reviewer is not a current ISSO, when the board decision is missing or out of order, or when AISP Section 4 does not take the ranking. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_ai_assessment.py) breaks each rule.
- [The board register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_board.py) passes with the new decision.
