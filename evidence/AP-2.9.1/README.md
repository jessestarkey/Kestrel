# AP-2.9.1: External Runtime Service Dependency Inventory and Governance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Tomás Herrera, ISSO), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-9 (partial), SA-9(5) (partial) |

## What Was Done

The external service inventory records every provider-hosted service an application calls in its request path. Each entry names the applications that call it, the purpose, the data classes sent, the credential, and the provider's residency, retention, and incident notification terms. Eight services are recorded, among them the foundation model deployment, governed with Third-Party/Foundation Model API Dependency Governance, and, from Phase 3, Purview Information Protection in the Microsoft 365 DoD tenant.

Residency is limited to US Gov Virginia, US Gov Arizona, and the DoD tenant. Every private endpoint in the network register is either a service's egress or a platform endpoint with its reason. Before a release is fielded, the inventory registration job scans the release configuration for provider hosts and refuses any host the inventory does not list for that application.

A new service enters through intake. The Purview egress rule does not exist yet, so that entry is marked planned with its egress pending.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external service inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/external-services.yaml) | Real, in this repository |
| [The inventory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_external_services.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_external_services.py) | Real, in this repository |
| [The release gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/external_services_gate.py), its [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_external_services_gate.py), and [the registration template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/inventory-registration.gitlab-ci.yml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, external runtime services | Real, in this repository |

## How It Was Verified

- The inventory check confirms every service has its consumers, purpose, data classes, credential, and terms, that residency stays within the allowed regions, and that every private endpoint is a service or a platform endpoint.
- Its test rejects 12 broken copies, among them a service in an unlisted region, an endpoint no entry explains, and a consumer that is not an application.
- The gate's test confirms an unlisted provider host fails a release and a listed one passes.
