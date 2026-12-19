# DI-5.2.5: Container/Workload Runtime Protection (CWPP)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

Defender for Containers now protects every AKS cluster, including the notebook and serving node pools. Each spoke turns on the Containers plan with its runtime sensor and agentless discovery, and the AKS module deploys the sensor on every node with the security workspace as its destination. The sensor detects malicious processes, container escapes, privilege escalation, and malware in running containers.

Its alerts follow the path Defender for Key Vault's already use. Continuous export writes each alert to the security workspace, and Splunk queries it, so Defender XDR's unconfirmed integration with a DoD tenant is not needed (CCB-2027-075). Splunk raises a high finding on every Kubernetes alert the sensor sends. The coverage baseline now names the sensor for the AKS class, in detect mode, and the check confirms the module deploys it.

Microsoft's documentation confirms the plan, its runtime workload detection, its runtime antimalware, and agentless discovery as available in Azure Government. It lists the sensor's verified node systems as Azure Linux 1.0 and 2.0, and does not name Azure Linux 3.0, which AKS runs from Kubernetes 1.32. Executing a binary absent from the image stays with Application Control's existing image immutability claim, and image scanning stays with the pipeline.

Items to confirm on a live system:
- That the sensor runs on the Azure Linux 3.0 nodes of a 1.32 cluster, and on a private cluster that routes egress through the hub.
- The plan's extension names, `ContainerSensor` and `AgentlessDiscoveryForKubernetes`, on the live subscription.
- A test alert on the dev/test cluster reaching Splunk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The spoke's Defender plans](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/tests/spoke.tftest.hcl) | Real, in this repository |
| [The AKS module's sensor](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/main.tf) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/tests/aks.tftest.hcl) | Real, in this repository |
| [The endpoint coverage baseline's AKS class](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) | Real, in this repository |
| [The container runtime detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| The sensor running on each cluster, and the first alert | Notional, would exist in a live system |

## How It Was Verified

- The spoke test confirms the Containers plan with its sensor, and the AKS module test confirms the sensor reports to the security workspace.
- The coverage check fails if a class detects without being the container sensor, or if the module stops deploying it.
