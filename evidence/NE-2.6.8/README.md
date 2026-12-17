# NE-2.6.8: API Gateway Runtime Policy Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the mission teams |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(1) (partial) |

## What Was Done

Only the routes each API's published schema declares exist at the gateway, so a call to any other route is refused. The API register stands in for the runtime API inventory until AP-5.7 builds it.

The gateway policy applies to every API and admits only a registered partner's verified certificate. Each API's policy runs it first, then limits each partner to 60 calls a minute by its certificate, below the edge's limit for the whole API.

KESTREL's only API is new and built from its own schema, so it enforces from the start rather than in report mode. Splunk raises calls on undeclared routes and sustained throttling.

Items to confirm on a live system:
- API Management records a call matching no operation with the reason the detection reads, owned by the Security Team, by 2028-09-30.
- The AP-5.7 runtime API inventory takes over the register's API list when it is built, owned by the Platform Team, by 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/api-protection.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_api_protection.py) | Real, in this repository |
| [The gateway policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/policies/global.xml.tftpl) and [API Management in the edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/api-management.tf) | Real, in this repository |
| [The API detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/api-gateway.yaml) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| The gateway's refusals of unrouted calls | Notional, would exist in a live system |

## How It Was Verified

- The API check confirms every API enforces, every API's policy runs the gateway policy first, and each client limit sits below the edge's. Its test rejects report mode and a client limit above the edge's.
- The edge root's tests confirm the gateway refuses unverified certificates and admits no one while no partner is registered.
