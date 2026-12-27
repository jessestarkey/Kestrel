# ID-3.1.1: Cloud Workload Identity Selection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-14, on the demo clock |
| Story | [ID-3.1](https://github.com/jessestarkey/Kestrel/issues/93) |
| Issue | [#94](https://github.com/jessestarkey/Kestrel/issues/94) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | IA-9 (partial) |

## What Was Done

Every cloud workload proves itself with the platform's native identity and holds no secret. Pods on AKS use AKS workload identity, with a managed identity federated to one cluster's token issuer for one namespace's service account. Azure ML compute, Container Instances groups, and virtual machines use an attached managed identity. Workloads the platform cannot identify, in the data center and at the alternate site, use the governed service accounts of ID-3.2.

The selection is recorded in AMP Section 4 and in [`workloads.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), where each identity is registered with its owning team. The spoke root builds each registered AKS identity and its federated credential, and grants it no role. Each role comes from the outcome that needs it, and ID-3.1.2 right-sizes them from Phase 2. The six pipeline runners are the first registered workloads, one identity for each runner's job pods.

## Artifacts

| Artifact | Kind |
|---|---|
| [The workload identity register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_workloads.py), and [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_workloads.py) | Real, in this repository |
| [The AKS module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/aks) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/tests/aks.tftest.hcl) | Real, in this repository |
| [The spoke root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/main.tf) | Real, in this repository |
| [AMP, Section 4, Account Lifecycle](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), version 1.2 | Real, in this repository |
| [Decision CCB-2027-024](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The managed identities and federated credentials in each subscription | Notional, would exist in a live system |

## How It Was Verified

- The workload check confirms every identity names a selected mechanism and a real spoke and cluster, and every runner has its own. A test proves six broken registers are rejected, and both run in the Validate infrastructure workflow.
- The AKS module test confirms each identity is trusted only for its own namespace and service account, and every spoke's test confirms its registered identities name its own clusters.
