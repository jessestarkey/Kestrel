# DE-2.3.5: Consistent Logging Coverage Enforcement (container/orchestration sources)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.3](https://github.com/jessestarkey/Kestrel/issues/1142) |
| Issue | [#1147](https://github.com/jessestarkey/Kestrel/issues/1147) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

A policy reports any AKS cluster whose diagnostic setting does not send its audit log to the security workspace in resource-specific tables. Under CCB-2027-067 the cluster module writes AKSAudit and AKSControlPlane rather than AzureDiagnostics, so data export can send them to Splunk. Container registries and container groups get a diagnostic setting deployed wherever it is missing. Artifactory's registry events arrive with Phase 2's image tracking.

## Artifacts

| Artifact | Kind |
|---|---|
| [The resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json), assigned by the [management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/main.tf) | Real, in this repository |
| [`kestrel-log-aks-audit`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-aks-audit.json), [`kestrel-log-container-registry`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-container-registry.json), and [`kestrel-log-container-instances`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-container-instances.json) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [The log routing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_log_routing.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_log_routing.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each definition's compliance state, and the remediation tasks' results | Notional, would exist in a live system |

## How It Was Verified

- The coverage check's test rejects an initiative without the AKS audit definition. They run in the Validate infrastructure workflow.
