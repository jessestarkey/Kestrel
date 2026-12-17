# NE-3.1.1: Centralized Network Telemetry and Analytics Platform

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [NE-3.1](https://github.com/jessestarkey/Kestrel/issues/441) |
| Issue | [#442](https://github.com/jessestarkey/Kestrel/issues/442) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Splunk is KESTREL's network telemetry and analytics platform. Earlier batches brought the cloud flow logs, the firewalls' logs through Panorama, and the sensors' records to it, each as its own source. This activity joined them into one view of the network, so a flow can be read against the segment it came from and a silent segment is noticed.

- The [network telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/network.yaml) names the sources each kind of place must send. Cloud hubs and spokes send VNet flow logs and firewall logs, the data center sends firewall and sensor logs, and the alternate site sends firewall logs. A place that differs, such as the IT/OT DMZ before Phase 2 or the recovery key network without a flow log, is listed with its reason.
- The renderer builds the places from the code that builds them, the hub's address space, its spokes map, and the segment plan. It writes them into a lookup in the parsing app. Splunk tags every firewall, sensor, and flow record with the segment and site at each end, so the three record types describe a conversation in one vocabulary.
- A new `vnet-flows` source brings the traffic analytics tables from the security workspace through the existing export, so cloud flows land in the network index beside the firewall logs.
- The [network telemetry detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-telemetry.yaml) raises any segment that expects traffic and has sent none for an hour.

The CSSP receives the same indexes through the indexers' existing feed. The network posture dashboard, Network Security Posture Dashboard, builds on this lookup in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The network telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/network.yaml) | Real, in this repository |
| [The renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) and [the rendered segment lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_parsing/lookups/kestrel_network_segments.csv) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the platform file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) | Real, in this repository |
| [The silent segment detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-telemetry.yaml) | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| The tagged flow records and the detection's first runs | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check confirms every place has telemetry, every exception names a real place and a reason, and every traffic source is mapped. It also confirms the detection reads the lookup at the register's silence window.
- The check's test proves broken registers are rejected, among them a segment with no telemetry, an exception for a missing segment, and a slower silence window.
- The renderer's check confirms the lookup matches the address plan, the hub, and the segment plan.
