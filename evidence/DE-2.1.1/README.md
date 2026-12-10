# DE-2.1.1: Control-Plane Activity Log Collection Centralization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-27, on the demo clock |
| Story | [DE-2.1](https://github.com/jessestarkey/Kestrel/issues/1126) |
| Issue | [#1127](https://github.com/jessestarkey/Kestrel/issues/1127) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every subscription's activity log and the Entra ID tenant's sign-in, audit, and provisioning logs go to the security workspace, in a subscription of its own. A policy in the resource logging initiative gives each subscription its activity log setting, and the logging root sets the tenant's. The workspace exports those tables to Event Hubs, and Splunk collects them.

On premises, the management platforms send their own logs. The APIC sends syslog over TLS to a new listener of its own, and the management controllers send through a Redfish event subscription that verifies the forwarder's certificate. The domain controllers and KVM hosts run universal forwarders, and the deployment server gives each host its source's inputs and its own site's outputs. None of these paths lands in a store the producing platform can change.

Tracing each path showed that the F10 and F43 firewall rules used each application's default port. The firewalls identify TLS syslog as ssl, whose default is 443, so those logs would have been dropped. Both rules now name Splunk's listener and receiving ports.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), with the forwarder inputs, listeners, and cloud tables | Real, in this repository |
| [The rendered forwarder apps and server classes](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/deployment_server/serverclass.conf) | Real, in this repository |
| [The management controller event subscription](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/bmc_hardening/tasks/main.yml) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with named services on the F10 and F43 rules, and [Panorama's service objects](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) | Real, in this repository |
| [CMP, Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention), version 0.16 | Real, in this repository |
| [Decision CCB-2027-068](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each source's first records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The Splunk render check confirms every rendered input, listener, and server class matches the source register.
- The rule base check confirms the F10 and F43 rules carry named services that cover every Splunk listener and the receiving port. Its test rejects a rule left on application-default ports and one that misses a listener.
- Panorama's OpenTofu test confirms the log rules use Splunk's ports, and the management controller test confirms the subscription points at the right listener over verified TLS.
