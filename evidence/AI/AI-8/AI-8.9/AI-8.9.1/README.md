# AI-8.9.1: Harmful/Policy-Violating Content Filtering

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [AI-8.9](https://github.com/jessestarkey/Kestrel/issues/904) |
| Issue | [#905](https://github.com/jessestarkey/Kestrel/issues/905) |
| Performed by | Ingrid Solberg, ML Team lead, with Jordan Ellery, PMO ISSE, and Kendra Voss, ISSO |
| Approved by | Configuration Control Board, [CCB-2027-200](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-15 (partial) |

## What Was Done

Microsoft approved KESTREL's application for modified content filtering, and the program built its side of the work against that approval. The content filter register sets KESTREL's use policy out as nine categories, each with the layer that decides it, the directions it screens, its action, and its escalation path.

The provider layer is two Azure OpenAI configurations, built by a new OpenTofu root on both the ML Prod and ML Dev/Test accounts. The standard configuration blocks hate, sexual, self-harm, and violent content at medium severity on prompts and completions. It also blocks direct prompt attacks and protected material. The ISR configuration differs in one respect: violence is annotated rather than blocked, as the approval grants.

The AI gateway names a configuration on every chat call in the `x-policy-id` header, overriding any copy the caller sent. Only the analyst assistant and the mission-planning agent take the ISR configuration, since only their use cases read finished ISR reports. Alert triage and the coding agent keep the standard one.

The guard layer is a new filter path on the output guard, which the gateway calls just before personal information screening, so that screening stays the last inbound step. It runs LLM Guard's Ban Topics scanner for two mission categories, disclosing sources and methods and collecting on a United States person. On the way out, the guard reads the ISR callers' violence annotations and flags a high-severity answer for the mission lead's weekly review.

The spill layer blocks a marking above CUI in any message, retrieved context, tool result, or response, after normalizing spacing, look-alike letters, and full-width forms. A new Splunk detection raises it at once as a possible spill under IRP Section 6, and the spillage register now names that detection for prompts. Each block or flag writes a misuse record with Presidio-redacted text, while a spill record keeps only a hash and a length.

The register also closes jailbreak finding JBF-2029-001, which had waited on this outcome. Its sources and methods category withholds an answer that explains how a collection capability works, and the fix held against 40 variants. KESTREL's filter blocks now also feed Production Abuse Monitoring beside the provider's.

Items to confirm on a live system:
- That both accounts honor the `x-policy-id` header in Azure Government, before the ISR use cases move to the new configuration.
- That the embedding deployments, which keep the provider default, carry no filter KESTREL must configure.
- That LLM Guard's Ban Topics thresholds of 0.7 hold their false refusal rate on production traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The content filter register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/content-filters.yaml) | Real, in this repository |
| [The guard's filter decisions](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/content_filter.py) | Real, in this repository |
| [The content-filters root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/content-filters), with its OpenTofu tests | Real, in this repository |
| [The AI gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl), content filter block | Real, in this repository |
| [The content filter detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/content-filter.yaml) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), Content filtering | Real, in this repository |
| [Microsoft's approval of modified content filtering](delivery-modified-filtering-approval.md) | Notional |
| The guard's filter service and its LLM Guard scanners | Notional |

## How It Was Verified

- [The content filter check](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/check_content_filters.py) holds the configurations to the approval, the principals to the approved use cases, and the categories to the output register and the detections. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/test_check_content_filters.py) rejects 40 broken copies and exercises the filter's decisions on notional requests and responses.
- The root's OpenTofu tests confirm both accounts carry both configurations and that the ISR one loosens only violence. `tofu validate` against azurerm 4.81.0 accepts the configurations, and the provider's own validation names the allowed modes, sources, and severities.
- The gateway's OpenTofu tests confirm the header, the filter path, the 422 refusal, the fail-closed 503, and that the filter runs before personal information screening on the chat API alone.
- Microsoft Learn's content filter pages were read for what approval permits, the annotation format, and the `x-policy-id` header, as the delivery record lists.
