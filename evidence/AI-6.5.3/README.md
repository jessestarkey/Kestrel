# AI-6.5.3: Version-over-Version Robustness Regression Block

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the Platform Team for the pipeline gate |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The release score gate now compares each of the candidate's results with the same result for the version it replaces. A result worse by more than two points in its metric's unit blocks promotion, even when it still meets the level's thresholds. The tolerance, set in the [release score register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/release-score.yaml), absorbs run-to-run noise.

The baseline is the replaced version's release score record, which the registration job now keeps on its inventory entry with its results. The first certified version has nothing to compare with, so its results become the first baseline. A managed model's configuration is compared on any change to its model version, system prompt, guardrails, retrieval sources, or tool authorizations. A regression the PMO ISSE cannot fix goes to the Risk Acceptance and Approval Log, and its granted acceptance makes the candidate's results the new baseline.

## Artifacts

| Artifact | Kind |
|---|---|
| [The release score gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_score.py) | Real, in this repository |
| [The regression tolerance](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/release-score.yaml) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), regression against the replaced version | Real, in this repository |

## How It Was Verified

- The gate test blocks a notional candidate whose white-box evasion rate rose two and a half points while it still met the AL 3 minimum.
- It promotes the same candidate under a granted acceptance, records the baseline reset, and treats a two-point change as noise.
- The check holds the tolerance to two points in each class's unit for every class the robustness register defines.
