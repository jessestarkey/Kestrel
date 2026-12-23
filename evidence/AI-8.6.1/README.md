# AI-8.6.1: Output Schema/Format Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Owen Pritchard, Platform Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-15 (partial) |

## What Was Done

Every model response is now checked against its contract before it leaves the serving layer. The output register sets one contract per gateway API. A chat completion has one assistant choice, a known finish reason, plain text content, and tool calls only to an agent for tools its request offered.

The analyst assistant and the triage use case must cite a source, by report or event ID, unless the answer says the reports do not answer the question. An embedding must carry 1536 numbers, no more and no fewer. The detection API is checked by its transformer against the output half of its model contract.

The AI gateway sends each generative response to the output guard after the fault counter and before the extraction step. A response that breaks its contract is replaced by the API's safe default, a 502 refusal with the withheld header. A guard that does not answer withholds too, so the check fails closed.

The transformer refuses a detection response whose label, box, count, or score breaks the contract, rather than returning an empty list. An empty list would read as a clear frame to the analyst.

Items to confirm on a live system:
- That the output guard service answers within its ten-second timeout at production load.
- That each consuming application shows its user the manual procedure on a 502 response carrying the withheld header.

## Artifacts

| Artifact | Kind |
|---|---|
| [The output register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/outputs.yaml), contracts and safe defaults | Real, in this repository |
| [The output guard logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/output_guard.py), contract checks | Real, in this repository |
| [The detection transformer](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/transformer.py), check_response | Real, in this repository |
| [The AI gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl), outbound guard step | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), output validation | Real, in this repository |
| The output guard service deployed in ML Prod | Notional |

## How It Was Verified

- The check holds every gateway API to a contract with a 5xx safe default, and every chat caller to its rules. The test rejects nineteen broken copies.
- The test withholds an uncited answer, a tool call to a non-agent, an unoffered tool, an unknown finish reason, and an embedding of the wrong width.
- The OpenTofu test confirms the policy calls the guard on the chat and embedding APIs, withholds on no answer, and skips the guard on the detection API.
- The APIM send-request, set-body, and set-status policies were checked against Microsoft's API Management policy reference.
