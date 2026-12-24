# AI-6.5.1: Model Release Risk Scoring Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the Platform Team for the pipeline gate |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The [release score register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/release-score.yaml) now defines how a candidate's unlike results become one score for each use case it serves. The PMO ISSE set the weights as a mission judgment after the robustness and privacy baselines, since no published authority sets them. The scheme has four inputs, and each is normalized before it is weighted.

First, each test class result becomes its gap between the target and the minimum, 0 at the target and 1 at the minimum. A class counts its worst item, so one weak attack is never averaged away, and the gap is weighted 5, or 10 at AL 4. Second, a class recorded as not applicable scores one point for each use case until a reported red team exercise attacks it, so it never reads as passed. Third, open red team findings add 3 for Medium and 1 for Low. Fourth, a known failure mode on the model card adds a point when the candidate's own results confirm it.

[AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) now states the normalization, the table of points, and the referral above 10 for each use case. The scheme is revised as a criterion change when the suites, the mission, or the AO's expectations change.

## Artifacts

| Artifact | Kind |
|---|---|
| [The release score register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/release-score.yaml) | Real, in this repository |
| [The scheme check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_release_score.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), the score and its table | Real, in this repository |
| Each candidate's score | Notional, once a candidate enters the gate |

## How It Was Verified

- The check holds the weights, the referral limit, and the red team points to AISP Section 7, and the blocking severities to the certification register.
- Its test rejects a flat weight at AL 4, a looser limit, averaging rather than the worst item, and a not-applicable class scored like a pass.
- The gate test scores a notional cloud detection version halfway to its minimum at 6.5 points, from the gap, the confirmed failure mode, and the untested classes.
