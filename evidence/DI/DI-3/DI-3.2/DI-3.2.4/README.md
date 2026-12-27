# DI-3.2.4: Container Orchestration Secure Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-26, on the demo clock |
| Story | [DI-3.2](https://github.com/jessestarkey/Kestrel/issues/226) |
| Issue | [#230](https://github.com/jessestarkey/Kestrel/issues/230) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial), CM-7 (partial) |

## What Was Done

Every AKS cluster is built from one OpenTofu module, so dev, test, stage, prod, and model serving clusters share one baseline. Each cluster has a private API server, access through Entra ID and Azure RBAC only, no local accounts or run command, FIPS-enabled Azure Linux nodes, and customer-managed keys for etcd and node disks. Its node pools run on the spoke's dedicated hosts, and its egress follows the spoke's route to the hub firewalls.

Each workload namespace starts from the namespace baseline, which enforces the restricted Pod Security Standard and denies all traffic until an application's flows are added. Each week, kube-bench checks every cluster's nodes against the CIS AKS Benchmark, and its namespace is the baseline's one exception to the restricted standard. The Policy-as-Code Evaluation outcome, AP-2.19, enforces the pod rules at admission.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AKS baseline module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/aks) and [each spoke's clusters](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/spokes) | Real, in this repository |
| [The namespace baseline and the kube-bench job](https://github.com/jessestarkey/Kestrel/tree/main/infra/kubernetes/baseline) | Real, in this repository |
| [The compute baseline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/check.py) and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/test_check.py) | Real, in this repository |
| [CMP, Section 4, Hardening Baselines and Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [Decision CCB-2027-015](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each cluster's weekly kube-bench results in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The module's tests confirm every node pool runs on the dedicated hosts with FIPS images and encryption at the host, access is private and through Entra ID only, and both keys are customer-managed. They refuse a cluster off the dedicated hosts and a one-node system pool.
- A test plans every spoke from its own values, and kubeconform validates the baseline manifests.
- The compute check confirms each dev/test spoke has its dev, test, and stage clusters, Platform Prod has the runners' node pool, and kube-bench runs the newest AKS benchmark its pinned version ships. They run in the Validate infrastructure workflow.
