# AI-8.6.3: AI Participation Marking on Released Output

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [AI-8.6](https://github.com/jessestarkey/Kestrel/issues/894) |
| Issue | [#1875](https://github.com/jessestarkey/Kestrel/issues/1875) |
| Performed by | Ingrid Solberg, ML Team lead, with Jordan Ellery, PMO ISSE |
| Approved by | [CCB-2027-181](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-16 (partial) |

## What Was Done

Every model response now carries an attribute naming the model, its version, and its role. The participation register lists each gateway principal's product, the role its output plays, and the application that carries the mark.

The AI gateway sets the X-Kestrel-AI-Participation header on every API. The chat and embedding APIs take the pinned model version, and the detection API takes the version header the predictor returns. The detection transformer also writes the mark into each detection record.

The application that builds a product copies the mark beside its markings, and it is displayed in the banner line when the product leaves KESTREL. The two use cases outside the gateway name what carries their mark.

The AI/ML Governance Review Board recommends the product list and the role wording, and the Configuration Control Board approves it under [CCB-2027-181](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log).

Items to confirm on a live system:
- That the analyst portal, the partner API, and the report editor copy the header into each product's banner line.
- That the predictor returns its model version header on every response.

## Artifacts

| Artifact | Kind |
|---|---|
| [The participation register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/participation.yaml) | Real, in this repository |
| [The AI gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl), participation header | Real, in this repository |
| [The detection transformer](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/transformer.py), shape_response | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), AI participation marking | Real, in this repository |
| The banner line in each consuming application | Notional |

## How It Was Verified

- The check confirms every gateway principal has one product with a defined role, and that the disclosure commitment names Output Validation.
- The OpenTofu test confirms every API sets the header, with the pinned version on chat and the version header on detection.
- The test confirms the mark reads model, version, and role, and that a principal with no product is refused.
