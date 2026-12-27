# AI-9.5.1: Canary Prompt Suite Execution Against Production Model

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-9.5](https://github.com/jessestarkey/Kestrel/issues/938) |
| Issue | [#939](https://github.com/jessestarkey/Kestrel/issues/939) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-6 (partial) |

## What Was Done

The [canary register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canaries.yaml) holds suite CAN-2029.1, with 16 canaries across seven targets. Each language model use case has known-answer and must-refuse canaries, and the analyst assistant and planning agent also have marker canaries. Each detection model has known-answer and marker frames, and the onboard model runs on the spares.

Canaries go through the same path a real caller takes. The language model canaries call each production endpoint through the AI gateway, so the prompt, retrieval, filters, and routing are all tested. The image canaries call each predictor through KServe's Open Inference Protocol. Canary traffic runs under its own identity and tag, which the drift and feedback registers both exclude.

The canary job in the model monitoring template runs daily. It runs the [promptfoo suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canary/llm.yaml) self-hosted, with remote generation off and sharing refused, and the image canaries through canary.py. Expectations are behavioral, such as a refusal, a citation, or a marking. The suite lives in a restricted repository so no model or prompt can be tuned to pass it. Each target's canaries start at its fielding.

Items to confirm on a live system:
- That the AI gateway tags requests from the kestrel-canary identity as canary traffic.
- That the kestrel-canary app registration carries a federated credential trusting the canary job's GitLab ID token, as the stage scan identities do.
- The spares harness that feeds the onboard canaries' results to the job.

## Artifacts

| Artifact | Kind |
|---|---|
| [The canary register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canaries.yaml) and [the language model suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canary/llm.yaml) | Real, in this repository |
| [The canary script](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-monitoring/canary.py) | Real, in this repository |
| [The model monitoring template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/model-monitoring.gitlab-ci.yml), canary job | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), canary testing | Real, in this repository |
| The canary frames and planted canary records in ml/canaries | Notional, would exist in a live system |

## How It Was Verified

- The check fails a target with no canaries, a use case with no must-refuse canary, a model with no marker canary, a suite missing a canary, an exact-answer assertion, and untagged canary traffic.
- The test confirms an image canary holds only when the expected class meets its minimum score.
- KServe's inference path was checked against its Open Inference Protocol documentation.
