# AI-8.5.1: Input Schema/Type Validation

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

Each API in the gateway register now names a closed JSON schema, which the gateway root loads as an API Management schema. The model policy validates every request body against it before any limit is counted, and refuses an unknown field or an unexpected content type with no attempt to repair it.

The chat schema bounds the message count, roles, content length, tools, and the output token request. The embedding schema bounds the input strings. The detection schema admits a single image tensor of type BYTES with a PNG or JPEG content type.

The detection model's transformer checks each image against the model input contract before the model sees it. It reads the image's real format from its header, then checks the dimensions, channels, bit depth, and the tensor shape and range, and refuses anything outside the contract.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI gateway register, with each API's input block](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) | Real, in this repository |
| [The request schemas](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/schemas/) | Real, in this repository |
| [The gateway root and its model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/) | Real, in this repository |
| [The model input contract](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/contracts.yaml) | Real, in this repository |
| [The detection transformer](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/transformer.py) | Real, in this repository |
| [AISP Section 2, Input validation](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The AI gateway check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ai_gateway.py) rule (7) ties each API's schema to its file and the detection API to the input contract. It requires a closed schema and a size limit within API Management's four megabyte ceiling. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ai_gateway.py) refuses 33 broken copies.
- The OpenTofu tests in the gateway root confirm every API validates its schema with prevent actions, before its rate limits.
- [The transformer test](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/test_transformer.py) refuses 16 malformed or disguised images and tensors.
