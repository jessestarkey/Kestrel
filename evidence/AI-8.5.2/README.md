# AI-8.5.2: Adversarial Input Filtering

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Kendra Voss, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10 (partial) |

## What Was Done

The gateway refuses any request whose body is compressed, larger than its API's size limit, or nested deeper than its API allows. The chat API also refuses a prompt over 64,000 characters and any invisible formatting characters, which can hide text from a reviewer.

The chat schema requires an output token ceiling of at most 4,096 on every request, so one stalling request cannot hold a model longer than its bound. The per-caller concurrency limits from the gateway's classes still cap the compute any caller can demand at once.

Each refusal is written to the gateway trace with its caller and reason. A Splunk detection raises a caller whose malformed requests run far above its usual rate. Adversarial examples are not in scope here, since Adversarial Evasion Robustness Testing measures them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI gateway register, with the input rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) | Real, in this repository |
| [The gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl) | Real, in this repository |
| [The malformed input detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-inputs.yaml) | Real, in this repository |
| [AISP Section 2, Input validation](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The AI gateway check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ai_gateway.py) rule (7) requires the identity encoding, the invisible character pattern, a depth bound on every API, and the output token ceiling on the chat API. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ai_gateway.py) refuses the broken copies.
- The OpenTofu tests in the gateway root confirm the compression, nesting, and invisible character refusals appear where they should.
- `python infra/splunk/render.py --check` confirms the rendered searches match the detections.
