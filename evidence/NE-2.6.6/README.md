# NE-2.6.6: Bot Management and Request Rate Limiting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the mission teams |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5 (partial) |

## What Was Done

Every WAF policy, including the gateway-level one, now runs Microsoft's Bot Manager rule set 1.1 beside the default rule set. Bad bots are blocked, verified good bots are allowed, and unknown bots are logged.

Each application names its sign-in paths, which carry a per-client limit of 20 requests a minute, far below the application's own limit. The partner API has no sign-in path, since API Management limits each partner by its certificate.

No KESTREL automation is exempted, since the partner systems are the only machine clients outside the boundary. Splunk raises a client that trips a sign-in limit, and a client the bot rule set blocks 50 times in an hour.

Items to confirm on a live system:
- Bot Manager rule set 1.1 is offered on the edge's gateway in Azure Government, owned by the Platform Team, by 2028-09-30.
- The mission teams confirm their applications' sign-in paths, owned by Mission Team 1 and Mission Team 2, by 2028-09-30.
- The firewall log carries RuleId, Action, ClientIp, and RuleSetType as the detections read them, owned by the Security Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_waf.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_waf.py) | Real, in this repository |
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/tests/edge.tftest.hcl) | Real, in this repository |
| [The edge bot detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/edge-bots.yaml) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| The gateway's firewall logs and any findings they raise | Notional, would exist in a live system |

## How It Was Verified

- The WAF check passes, and its test rejects twenty broken registers, including a missing bot rule set, a sign-in limit above its ceiling, and sign-in paths left out.
- The edge root's tests pass, confirming every policy runs the bot rule set and Confluence's sign-in limit sits below its whole-application limit.
