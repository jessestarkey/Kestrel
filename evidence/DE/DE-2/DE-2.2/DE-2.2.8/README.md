# DE-2.2.8: Consistent Logging Coverage Enforcement (data-service sources)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/1133) |
| Issue | [#1141](https://github.com/jessestarkey/Kestrel/issues/1141) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Azure Policy evaluates every data service against the logging its class requires, continuously. The initiative deploys a diagnostic setting where one is missing, and remediation tasks fix resources from before it. The assignment holds only the roles its definitions name.

A check in the Validate infrastructure workflow confirms every managed service in the integration register is covered by a definition or its own module. A second check, added under CCB-2027-067, traces every table those settings write to Splunk: through the workspace's data export, or through the heavy forwarder's query of AzureDiagnostics. It also requires each type that offers its own tables to use them. On premises, the source register in infra/splunk records each data source's connection, and StorageGRID's is waiting on its build.

## Artifacts

| Artifact | Kind |
|---|---|
| [The resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json), assigned by the [management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/main.tf) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [The log routing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_log_routing.py), [its table map](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/log-tables.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_log_routing.py) | Real, in this repository |
| [Splunk's cloud log inputs](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) and the rendered heavy forwarder app | Real, in this repository |
| The Azure Government pilot of the Microsoft Cloud Services add-on | Notional, would exist in a live system |
| [The management group's tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each definition's compliance state, and the remediation tasks' results | Notional, would exist in a live system |

## How It Was Verified

- The coverage check's test rejects six gaps, including an initiative without SQL auditing, the vault definition, or API Management.
- The routing check's test rejects ten broken setups, each for its own reason, including AzureDiagnostics on the export list and a written table that never leaves the workspace.
- The management group's tests confirm every logging definition has a remediation task, and the identity holds only three roles. They run in the Validate infrastructure workflow.
