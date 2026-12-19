# DE-2.3.2: Container Runtime Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

The AKS module now associates a Container Insights data collection rule with every cluster it builds. The rule sends container output, Kubernetes events, and the pod, container, and node inventories to the security workspace. Kubernetes events record each container's start, stop, image pull, failed mount, and kill.

The inventories tie each container ID to its pod, namespace, node, and image digest at collection, since container IDs last only minutes. A workload identity is attached to the pod through its service account, which the pod inventory names. The module refuses a cluster that drops any of the four required streams.

The module also runs the Defender for Containers sensor on every node against the security workspace, and each spoke turns on the Containers plan. The sensor's runtime detections leave through continuous export as Defender alerts, reach Splunk through the platform alerts source, and open or join an incident record.

Defender does not expose the sensor's raw process and file events outside its own portal. Splunk therefore sees in-container process behavior only through Defender's alerts, which is recorded as a limitation rather than covered by a second sensor. The endpoint coverage register now shows the AKS node sensor as deployed.

Items to confirm on a live system:
- The Container Insights extension name and the stream names the data collection rule uses in Azure Government, owned by the Platform Team, at the next cluster build.
- That Defender for Containers runtime detections reach the platform alerts source with the cluster and pod named, owned by the Security Team, at the first runtime alert.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AKS module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/tests/aks.tftest.hcl) | Real, in this repository |
| [The Containers plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) and [the response binding](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/threat-protection.yaml) | Real, in this repository |
| [The Splunk routes](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), with the container output query, and [the endpoint coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) | Real, in this repository |
| [The container logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_container_logging.py) and its test | Real, in this repository |
| Kubernetes events and container inventories in the k8s index | Notional, would exist in a live system |

## How It Was Verified

- The AKS module tests confirm the sensor and the collection rule report to the security workspace, and refuse a cluster without Kubernetes events. Every spoke plans with the Containers plan on.
- The container logging check confirms each Container Insights table reaches the k8s index, by export and routing or by the container output query. The log routing check confirms each table is produced and routed.
