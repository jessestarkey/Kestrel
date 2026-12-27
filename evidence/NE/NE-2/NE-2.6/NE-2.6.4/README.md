# NE-2.6.4: WAF Policy and Service Endpoint Associations

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/394) |
| Issue | [#398](https://github.com/jessestarkey/Kestrel/issues/398) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it binds the SI-10 policy to the endpoints in the request path |

## What Was Done

Every listener on the edge gateway is now bound to its application's WAF policy. Each application has an HTTPS listener and an HTTP listener that only redirects, and the edge root binds both to the same policy. The gateway-level policy covers anything added later without its own binding.

The bindings come from the same application list that builds the listeners, so a new application cannot gain a listener without a policy. An application missing from the WAF register stops the plan, rather than falling back to the gateway policy unnoticed.

The partner interface's policy fronts API Management, which adds its own schema validation behind the gateway. That validation belongs to API Protection Policy and Schema Validation, not to this outcome.

## Artifacts

| Artifact | Kind |
|---|---|
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf), each listener's `firewall_policy_id`, with [its OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/tests/edge.tftest.hcl) | Real, in this repository |
| The gateway's listener and policy bindings as Azure shows them after the first apply | Notional |

## How It Was Verified

- An applied test with mocked providers confirms every listener is bound to a policy. A planned test confirms that an application missing from the register fails the policy's precondition.
- The per-listener and per-URI policy precedence was read from Microsoft's documentation, which states that a listener's policy overrides the gateway-level one.
