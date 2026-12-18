# AI-1.3.1: Model Architecture/Vendor Selection Criteria Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | SA-4 (partial), SR-5(2) (partial) |

## What Was Done

AISP Section 2 now fixes seven selection criteria before any candidate is weighed: publisher, training data, licensing, format, support, evidence, and fit. The evidence criterion is new. It asks what the producer will provide, such as a disclosed corpus, a signed artifact, or a support commitment.

The plan states why the criteria come first. Criteria written after prototyping tend to describe the model already chosen.

## Artifacts

| Artifact | Kind |
|---|---|
| [AISP Section 2](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |
| [The selection records](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/selections.yaml) | Real, in this repository |

## How It Was Verified

- [The selection check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_selection.py) fails if the records' criteria differ from AISP Section 2's list, or if the evidence criterion is missing.
