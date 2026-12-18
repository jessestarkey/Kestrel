# DI-4.4.1: Compute Baseline Drift Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

The compute monitor compares every VDI desktop, data center and alternate site server, management controller, and cluster with its baseline each hour. In the cloud, it reads Azure Policy's compliance states and Defender for Cloud CSPM's assessments for each class the platform baselines name. On premises, it compares each host's latest STIG scan with the checklist the ISSOs last accepted in STIG Manager. A rule the accepted checklist passed that the latest scan fails is drift.

Inside the clusters, Gatekeeper's audit reports running workloads that left the baseline, and kube-bench reports each node weekly. Neither reached Splunk before. The AKS module now turns on Container Insights to the security workspace, and a new Splunk query reads only those two namespaces. Detections raise a failed kube-bench check and a Gatekeeper audit violation. Each finding is rated by where its asset sits, and a stale-job detection raises a job that stops writing.

Items to confirm on a live system:
- The key import host's Azure sign-in holds Reader at the KESTREL management group and can run the three Resource Graph queries, owned by the Platform Team, by 2028-12-15.
- Container Insights on AKS in Azure Government writes ContainerLogV2 with the columns the query reads, owned by the Platform Team, by 2028-12-15.
- kube-bench's JSON report names its failed-check total as the detection reads it, owned by the Platform Team, by 2028-12-15.
- STIG Manager's checklist export returns each host's accepted and latest checklists as CKLB files, owned by the Platform Team with the ISSOs, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml) | Real, in this repository |
| [The drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/drift.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/test_drift.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-configuration-drift.yml) | Real, in this repository |
| [The drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/configuration-drift.yaml) | Real, in this repository |
| [The AKS module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/main.tf) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/tests/aks.tftest.hcl) | Real, in this repository |
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) | Real, in this repository |
| [CMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The hourly drift results, service desk requests, and dashboards in Splunk | Notional, would exist in a live system |

## How It Was Verified

- In the drift job's test, each STIG rule accepted as not a finding and now open is drift, and so is a host with no scan since its accepted checklist.
- The AKS module's OpenTofu test passes, including a new run that requires Container Insights to report to the security workspace.
- The Splunk render and its check pass with the new source, the cluster runtime query, and the detections.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6.
