# AI-8.1.1: Query Pattern Anomaly Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Kendra Voss, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

The detection model's transformer marks each response with a coarse cell for its input, a difference hash, and whether any score fell near the decision threshold. The gateway writes both, with the caller and model version, to its trace and then strips them from the response.

Three Splunk detections compare each caller with its own seven-day baseline. They raise a sweep across many more input cells than usual, a run of near-duplicate inputs that looks like perturbation, and a share of boundary responses far above the caller's norm. A fourth raises a partner whose volume climbs far above its thirty-day baseline.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model input contract, with the extraction settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/contracts.yaml) | Real, in this repository |
| [The detection transformer](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/transformer.py) | Real, in this repository |
| [The extraction detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-extraction.yaml) | Real, in this repository |
| [AISP Section 2, Extraction abuse](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The AI gateway check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ai_gateway.py) rule (8) confirms the transformer writes every header the gateway reads.
- [The transformer test](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/test_transformer.py) confirms the cell is stable for one image and the boundary mark follows the contract's margin.
- `python infra/splunk/render.py --check` confirms the rendered searches match the detections.
