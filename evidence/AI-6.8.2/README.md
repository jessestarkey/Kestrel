# AI-6.8.2: Optimization Material-Change Classification and Re-Certification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The [optimization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml) now classifies every optimization event as a material model update that produces a new candidate version. The version routes back through AI Threat Modeling's re-review, a re-derivation of its robustness requirements, and full Certification to Field.

Three places enforce the rule. First, the release score gate blocks an optimized artifact that claims the retraining fast path. Second, [register_model.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) refuses an optimized version that names no event, technique, or source version, or that took the fast path. Third, the optimization check fails an event that keeps its source version or names no certification record. [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) now states the rule.

## Artifacts

| Artifact | Kind |
|---|---|
| [The material change rule](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml) | Real, in this repository |
| [The registration refusal](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) | Real, in this repository |
| [The fast path block](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_score.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), optimization | Real, in this repository |

## How It Was Verified

- The registration test refuses an optimized version on the fast path and one naming no event.
- The gate test blocks an optimized artifact on the fast path, and the optimization test rejects an event that keeps its version.
