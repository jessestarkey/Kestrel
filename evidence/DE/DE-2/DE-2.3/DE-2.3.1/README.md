# DE-2.3.1: Kubernetes Control Plane Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.3](https://github.com/jessestarkey/Kestrel/issues/1142) |
| Issue | [#1143](https://github.com/jessestarkey/Kestrel/issues/1143) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every AKS cluster sends its API server audit log, the API server's own log, and its Entra ID authorization records to the security workspace, off the cluster. The AKS module sets this when it builds a cluster, so every dev, test, stage, prod, and serving cluster has it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AKS module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/aks) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each cluster's audit records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The coverage check confirms the AKS module sends kube-audit, and the AKS module's tests plan every cluster with it. They run in the Validate infrastructure workflow.
