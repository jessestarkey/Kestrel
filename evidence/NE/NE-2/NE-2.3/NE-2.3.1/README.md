# NE-2.3.1: Service Native Firewall Capability Enablement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-2.3](https://github.com/jessestarkey/Kestrel/issues/376) |
| Issue | [#377](https://github.com/jessestarkey/Kestrel/issues/377) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7 (partial) |

## What Was Done

Every platform service KESTREL has built now has its own firewall on and denying by default, behind its private endpoint. The Platform Team checked each service's settings before changing anything:
- **Already set:** the spoke Key Vaults and the file share storage denied every source with no trusted service exception. The PostgreSQL servers and the security workspace took no public traffic.
- **Fixed:** the evidence and backup storage accounts had public access off but no firewall block, which Azure treats as allow by default. The Event Hubs export namespace had no network rule set. All three now deny every source, with no trusted service exception.
- **The one exception:** the flow log storage account admits Network Watcher as a trusted service and nothing else, under CCB-2027-022.

Enforcement now runs at three layers. First, Azure Policy gains three definitions in the IL5 secure configuration initiative. They deny a storage account or key vault whose firewall does not deny by default, and an Event Hubs namespace with public access. Second, the plan rules refuse an omitted or open firewall block on storage, Key Vault, and Event Hubs, and add Event Hubs to the public access rule. Third, a check fails on any platform service in the code that has no entry in the new service firewall register.

The register also lists Azure SQL, AI Search, the feedback endpoints' queues, and the foundation model as planned for Phase 2. Each takes the same settings when its root is written.

Having said that, Azure Policy has no definition here for PostgreSQL's or Azure AI services' network settings. Their aliases could not be confirmed, so the plan rules and the check hold those services instead.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service firewall register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-firewalls.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_service_firewalls.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_service_firewalls.py) | Real, in this repository |
| The [storage](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-storage-firewall-default-deny.json), [key vault](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-keyvault-firewall-default-deny.json), and [Event Hubs](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-eventhub-public-network-disabled.json) policy definitions | Real, in this repository |
| [The plan rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/secure_config.rego), with their OPA tests | Real, in this repository |
| The evidence, backup, and logging roots, with their OpenTofu tests | Real, in this repository |
| The policies' first compliance scan | Notional |

## How It Was Verified

- The evidence, backup, and logging roots' OpenTofu tests confirm each firewall denies by default with no trusted service exception.
- The OPA tests cover an omitted firewall, a firewall allowing by default, and a public Event Hubs namespace.
- The policy aliases were read from three of Microsoft's built-in definitions. They are "Storage accounts should restrict network access", "Azure Key Vault should have firewall enabled or public network access disabled", and "Event Hub Namespaces should disable public network access".
- Microsoft's Azure Government comparison lists Storage, Key Vault, and Event Hubs with no exceptions for these features.
