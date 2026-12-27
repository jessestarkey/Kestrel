# AI-8.2.2: Abusive Client Detection and Blocking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-8.2](https://github.com/jessestarkey/Kestrel/issues/879) |
| Issue | [#881](https://github.com/jessestarkey/Kestrel/issues/881) |
| Performed by | Ruth Castellanos, chief engineer, with Kendra Voss, ISSO |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5 (partial) |

## What Was Done

The gateway counts each caller's refusals for exceeding its limits. A caller refused fifty times in five minutes is blocked for an hour without a person acting, and the gateway records the decision in its trace. A longer block is an entry in the register's block list, which the gateway reads as a named value, with the principal, the reason, who decided, the date, and the ticket.

Reinstatement follows one path. The owning team asks through the service desk, an ISSO confirms the cause is fixed, and a reviewed merge request under the CMP removes the entry.

Each call is logged with its caller, owning team, user, and admission decision, so a refusal traces back to a team. Three Splunk detections raise a caller exhausting its limits for an hour, a caller blocked more than once in a day, and calls from unadmitted principals or a team throttled across several principals. The partner gateway's detections now exclude the AI gateway's records, which share the edge index.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI gateway register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) | Real, in this repository |
| [The AI gateway root and its policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/) | Real, in this repository |
| [The rule base, with every model flow sent to the gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) | Real, in this repository |
| [AISP Section 2, AI gateway](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |
| [The AI gateway detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-gateway.yaml) | Real, in this repository |

## How It Was Verified

- [The AI gateway check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ai_gateway.py) ties the register to the inventory, the use cases, the vendor API register, the rule base, the gateway policies, and the root's caller identities. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ai_gateway.py) refuses 17 broken copies.
- The OpenTofu tests in the root confirm the gateway is private, every API carries the class policy, tokens are validated, and the log carries the caller with no body.
- `python infra/splunk/render.py --check` confirms the rendered searches match the detections, and the Splunk check confirms the sources stay at 480 GB.
