# DE-2.7.2: Firewall Activity Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-09, on the demo clock |
| Story | [DE-2.7](https://github.com/jessestarkey/Kestrel/issues/1166) |
| Issue | [#1168](https://github.com/jessestarkey/Kestrel/issues/1168) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every rule in the shared rule base carries the `kestrel-splunk` log forwarding profile. It sends traffic, threat, URL, WildFire, data, decryption, and authentication logs to the data center's Splunk forwarders over TLS, and to Panorama, and each traffic record names the rule that matched it. Configuration and system logs go the same way through the hubs' template, so every rule change is recorded.

Because the firewalls send from their management interfaces, a new flow, F43, lets the out-of-band networks and the cloud hub's management subnet send syslog one way to the security monitoring segment. The rule base check rejects any rule that opens a connection into a management network, or lets one send anything else. The forwarders' listener for firewall logs accepts only those networks.

During a data center loss, firewall syslog has no receiver. Each firewall still logs locally and to Panorama, and the board accepted this in CCB-2027-022.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [Rule f43-management-logs-to-monitoring](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), and flow F43 in [the system description](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md) | Real, in this repository |
| [The rule base check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py) and [the segment check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_segments.py), with their tests | Real, in this repository |
| [The forwarders' syslog listeners](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_syslog_inputs/default/inputs.conf), rendered from [the source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-022](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The firewall records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The Panorama tests confirm every rule forwards through the profile, every log type reaches Splunk and Panorama, both forwarders receive over TLS, and configuration changes are sent.
- The rule base test proves eleven broken rule bases are rejected, including a management network sending more than logs and a connection into one. The segment test proves seven broken plans are rejected, including an out-of-band network sending logs elsewhere.
- The Splunk check confirms each listener has its own port and accepts only named networks. All of these run in the Validate infrastructure workflow on every change.
