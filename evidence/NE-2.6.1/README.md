# NE-2.6.1: WAF Service Selection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/394) |
| Issue | [#395](https://github.com/jessestarkey/Kestrel/issues/395) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it stands up the enforcement point the rule set then populates |

## What Was Done

The Security Implementation Plan selected Application Gateway WAF v2 for every user-facing web application and API Management for partner interfaces. The edge root already deployed the gateway privately in the DMZ, with a single gateway-level policy. This activity turned that policy into a managed service with one policy per application.

A WAF register now names every application the edge fronts, and the edge root builds a policy for each one from it. One policy per application lets a new application tune in Detection mode while every other application keeps blocking. The gateway-level policy stays in Prevention mode as a backstop for any listener added without its own policy.

Every policy runs Microsoft's Default Rule Set 2.1, built on OWASP CRS 3.3.2, in place of the OWASP 3.2 rule set the edge carried before. Microsoft recommends Default Rule Set 2.2, built on CRS 3.3.4. The Platform Team will adopt it once both the provider and Azure Government offer it, after a tuning pass. The CMP's Section 10 now records the service, its rule set, and its policies.

Items to confirm on a live system:
- That Default Rule Set 2.1 is offered to Application Gateway WAF v2 policies in US Gov Virginia, and whether 2.2 is offered yet. Azure Government's service comparison page has no WAF section to settle this.

## Artifacts

| Artifact | Kind |
|---|---|
| [The WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_waf.py) and its test | Real, in this repository |
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf), with its OpenTofu tests | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |

## How It Was Verified

- The check confirms that the register and the edge's application list name the same applications, and that the rule set is Microsoft's Default Rule Set at version 2.1 or later. Its test rejects an application the edge fronts left out of the register, the old OWASP rule set, and an older Default Rule Set.
- The edge root's tests confirm one policy per application on the managed rule set, and reject an application with no register entry.
- Microsoft's Application Gateway WAF documentation was read for the rule set versions, the CRS release each is built on, and anomaly scoring.
