# AI-8.2.1: API Rate Limiting and Quota Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-8.2](https://github.com/jessestarkey/Kestrel/issues/879) |
| Issue | [#880](https://github.com/jessestarkey/Kestrel/issues/880) |
| Performed by | Ruth Castellanos, chief engineer, with Ingrid Solberg, ML lead |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5 (partial) |

## What Was Done

Every model endpoint in ML Prod now sits behind its own internal API Management instance, the AI gateway, in a new subnet of the ML Prod spoke. The partner gateway in the DMZ was not reused, since its policy admits only partner certificates. The rule base and the flow map now send every flow into the models to the gateway's address alone, including the coding agent's flow F39.

The gateway register places each of seven calling workloads in one of four classes. Interactive and agent classes limit calls, concurrent requests, and tokens per minute and per day for each workload, and add limits for each user the calling service names. Automation and inference classes limit each workload only. Detection inference is limited by calls, and the foundation and embedding models by tokens. No caller may hold more than a quarter of a model's capacity.

The gateway admits a caller only by its validated Entra token, never by its address, and refuses a caller the register does not admit. NOTIONAL: the caller application IDs and capacities are planning values, confirmed when each service deploys.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI gateway register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) | Real, in this repository |
| [The AI gateway root and its policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/) | Real, in this repository |
| [The rule base, with every model flow sent to the gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) | Real, in this repository |
| [AISP Section 2, AI gateway](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |
| [The class and model policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/) | Real, in this repository |

## How It Was Verified

- [The AI gateway check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ai_gateway.py) ties the register to the inventory, the use cases, the vendor API register, the rule base, the gateway policies, and the root's caller identities. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ai_gateway.py) refuses 17 broken copies.
- The OpenTofu tests in the root confirm the gateway is private, every API carries the class policy, tokens are validated, and the log carries the caller with no body.
