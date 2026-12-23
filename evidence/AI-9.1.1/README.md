# AI-9.1.1: Model Performance/Output Drift Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

The model monitoring template now runs a daily output drift job beside input drift, under the output drift register. It watches the same seven targets: the three first-party models and the four language model use cases.

Each target is measured per segment on output class balance, confidence, rejection rate, and accuracy against returning corrections, or refusal, withheld, and length rates for a use case. The reference is the summary recorded with the certified version, and changes only with a new one.

The window excludes canary and test traffic, and a segment below its minimum is skipped. Each window writes a model record to the app index under a new logging class, so no source or index was added.

Items to confirm on a live system:
- That the Evidently image summarizes outputs with the same segments the register names.
- That the reference summary is attached as an OCI referrer at certification.

## Artifacts

| Artifact | Kind |
|---|---|
| [The output drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/output-drift.yaml) | Real, in this repository |
| [The output drift decision](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/output_drift.py) | Real, in this repository |
| [The model monitoring template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/model-monitoring.gitlab-ci.yml), output-drift job | Real, in this repository |
| [The logging schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml), model class | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), output drift | Real, in this repository |

## How It Was Verified

- The check confirms output drift watches the same targets as input drift, each with its metrics, segments, and ground truth. The test rejects twenty-three broken copies.
- The test confirms a reference from another version, a window with canary traffic, and a thin window are not decided.
