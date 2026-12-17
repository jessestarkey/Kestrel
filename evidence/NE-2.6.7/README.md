# NE-2.6.7: API Protection Policy and Schema Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the mission teams |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10(5) (partial), SI-10 (partial), SI-10(6) (partial) |

## What Was Done

API Management now sits in the DMZ's apim subnet in internal mode, behind the edge's WAF. The API register names each API, and the edge root imports each API's published schema as its operations.

Each API's policy validates every parameter and body against the schema in prevent mode, and refuses any field the schema does not list. It refuses a call whose nation in the path is not the caller's own, which stops one partner reading another's objects.

The edge overwrites the client certificate headers on every request with what it verified itself. The gateway admits only a verified certificate that a partner registration names, so until a partner nation onboards in Phase 3, every call is refused.

Splunk raises validation refusals, unregistered clients, and unrouted calls.

Items to confirm on a live system:
- The edge's mutual TLS for the partner listener is configured once the first partner nation's trust anchor is added, owned by the Platform Team, by 2028-10-31.
- API Management's gateway log carries LastErrorSource and LastErrorMessage as the detections read them, owned by the Security Team, by 2028-09-30.
- Whether API Management's first build needs public access left on, and if so a one-time board exemption for it, owned by the Platform Team, by 2028-09-30.
- Mission Team 2 confirms the published schema matches the partner backend, owned by Mission Team 2, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/api-protection.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_api_protection.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_api_protection.py) | Real, in this repository |
| [The partner API schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/apis/partner-products.openapi.yaml) | Real, in this repository |
| [API Management in the edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/api-management.tf), [the API policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/policies/api.xml.tftpl), and [the tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/tests/edge.tftest.hcl) | Real, in this repository |
| [The API detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/api-gateway.yaml) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| The gateway's logs and the partner onboarding records | Notional, would exist in a live system |

## How It Was Verified

- The API check passes, and its test rejects twenty-one broken setups, including a body that accepts extra fields, an unbounded parameter, and a route without the nation.
- The edge root's tests pass, confirming the partner API is imported from its schema and its policy refuses bodies outside it.
