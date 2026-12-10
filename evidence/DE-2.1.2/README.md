# DE-2.1.2: Consistent Logging Coverage Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-27, on the demo clock |
| Story | [DE-2.1](https://github.com/jessestarkey/Kestrel/issues/1126) |
| Issue | [#1128](https://github.com/jessestarkey/Kestrel/issues/1128) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Azure Policy already deploys the activity log setting to every subscription, and the log routing check traces each table to Splunk. This activity adds the same enforcement for the on-premises sources. The Splunk check now fails any infrastructure or identity source marked configured without a path in code.

A path is a forwarder input for inventory groups that exist and hold hosts, a TLS listener, an Ansible role that exists, cloud tables in the workspace export, or other sources whose paths carry it. The alternate site's source is carried by the directory, hypervisor, CyberArk, management controller, and firewall sources, and the check confirms each has a path of its own. Because the server classes come from the Ansible inventory, a host added to an inventory group is covered on the next render.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test of broken setups](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [The Splunk source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [The log routing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_log_routing.py) | Real, in this repository |
| [Decision CCB-2027-068](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The Splunk check passes on the current register, with 18 sources configured and every one traced to a path.
- Its test rejects 23 broken setups, five of them new. They are a configured source with no path, a forwarder for a missing inventory group, and an identity table missing from the export. The other two are a role that does not exist, and coverage by a source with no path of its own.
- Both checks run in the Validate infrastructure workflow on every change.
