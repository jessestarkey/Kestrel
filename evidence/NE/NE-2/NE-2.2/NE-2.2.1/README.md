# NE-2.2.1: Service Virtual Network Deployments

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-29, on the demo clock |
| Story | [NE-2.2](https://github.com/jessestarkey/Kestrel/issues/371) |
| Issue | [#372](https://github.com/jessestarkey/Kestrel/issues/372) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CA-9 (partial) |

## What Was Done

Twelve managed services are joined to KESTREL’s network, and the service integration register records each one. Application Gateway, API Management, the AKS clusters, and the Azure Machine Learning compute are injected into dedicated subnets. The agent tools’ Container Instances run in a subnet delegated to them, and the data services are reached only through private endpoints.

The spoke module now delegates a subnet to a service, and the DMZ gained a subnet for API Management.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service integration register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-integration.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_services.py), and [the test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_services.py) | Real, in this repository |
| [The spoke module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/spoke/main.tf), which now delegates a subnet to a service, and [the spoke files](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/spokes) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| [Decision CCB-2027-013](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [Each spoke’s card in the landing zone console](https://jessestarkey.github.io/Kestrel/landing-zone/#topology), listing its managed services and connections | Real, in this repository |
| Each service’s deployment in its spoke subscription | Notional, would exist in a live system |

## How It Was Verified

- The register check confirms every service sits in a subnet its spoke has, every delegation matches the spoke file, and every connection out of a spoke names its ports and documented flows. It also confirms the shared rule base allows each connection for those flows. Its test rejects eight broken registers. They run in the Validate infrastructure workflow.
