# NE-3.2.1: Cloud-Native Firewall Advanced Threat Protection Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-3.2](https://github.com/jessestarkey/Kestrel/issues/444) |
| Issue | [#445](https://github.com/jessestarkey/Kestrel/issues/445) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(1) (partial) |

## What Was Done

Threat Prevention is now part of the shared rule base's code rather than a predefined profile picked in the console. Before this activity, every allow rule carried a `kestrel-strict` group that pointed at Palo Alto's built-in strict profiles, so the program could not show which signatures it enforced or change them through review. The Panorama root now builds KESTREL's own vulnerability and anti-spyware profiles, two profile groups, and the content schedule from `threat-prevention.yaml`.

The deployment has three parts. First, the license register records the Threat Prevention subscription on every firewall under contract C08. Second, the hubs' template installs applications and threats content each hour after a six hour threshold, which follows Palo Alto's security-first guidance of six to twelve hours, and syncs it to each pair's peer. Third, every firewall's matches already reach Splunk in its threat log through the `kestrel-splunk` forwarding profile, so one search covers the cloud hub, the data center hub, and the alternate site firewall.

Two Splunk detections use that view. One raises any critical or high match at any firewall, and the other flags a firewall whose threat logs stop for six hours. A lapsed license or a broken forwarder would leave a boundary unwatched.

Items to confirm on a live system:
- That the Threat Prevention subscription is active on each VM-Series in Azure Government. Palo Alto documents the VM-Series there, but its page does not name the subscription.
- That the Palo Alto add-on splits `pan:firewall` into `pan:threat` and `pan:system` with the field names the detections use.
- Throughput on each hub with the blocking profiles attached, as the SADD asks before deep inspection is enabled on an existing boundary.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intrusion prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_threat_prevention.py) and its test | Real, in this repository |
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf), with its OpenTofu tests | Real, in this repository |
| [The intrusion prevention detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/intrusion-prevention.yaml) | Real, in this repository |
| [The license register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/licenses.yaml), contract C08 | Real, in this repository |
| Each firewall's license page and its first content install | Notional |

## How It Was Verified

- The Panorama root's OpenTofu tests confirm the blocking set resets critical matches, each group carries its own rule sets, and content installs after at least a six hour threshold.
- The provider's resources and attributes were checked against the schema of PaloAltoNetworks/panos 2.0.15, the version the lock file pins.
- The content threshold follows Palo Alto's best practice pages for applications and threats content, security-first and mission-critical.
- The Splunk check confirms both detections have a routed severity, a security domain, and a drilldown.
