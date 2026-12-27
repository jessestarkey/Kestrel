# NE-2.2.3: Load Balancer and Edge Listener Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-29, on the demo clock |
| Story | [NE-2.2](https://github.com/jessestarkey/Kestrel/issues/371) |
| Issue | [#374](https://github.com/jessestarkey/Kestrel/issues/374) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-7 (partial) |

## What Was Done

Application Gateway WAF v2 fronts every user-facing application as a private deployment with no public IP. Each application gets one HTTPS listener for its own host name, and plain HTTP is only ever redirected to it.

TLS accepts version 1.2 and later, with only AES-256-GCM and SHA-384 suites under CNSA. Backends are reached over HTTPS by internal names, and the WAF blocks in Prevention mode with a rate limit for each application.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `edge` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/edge) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/tests/edge.tftest.hcl) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| [Decision CCB-2027-013](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [Each spoke’s card in the landing zone console](https://jessestarkey.github.io/Kestrel/landing-zone/#topology), listing its managed services and connections | Real, in this repository |
| The DoD PKI server certificate in the DMZ’s Key Vault, and the gateway’s apply output | Notional, would exist in a live system |

## How It Was Verified

- The edge tests confirm the gateway is private only, each application has one HTTPS listener, plain HTTP only redirects, backends use HTTPS, and TLS starts at 1.2. They also confirm the WAF blocks and rate-limits each application, and they reject a non-CNSA suite and a public backend. They run in the Validate infrastructure workflow.
