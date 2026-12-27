# DE-2.7.3: DNS Query Data Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-09, on the demo clock |
| Story | [DE-2.7](https://github.com/jessestarkey/Kestrel/issues/1166) |
| Issue | [#1169](https://github.com/jessestarkey/Kestrel/issues/1169) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

The [DNS logging role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dns_logging/defaults/main.yml) turns on query and response logging at the Infoblox Grid level, through the Grid Master's WAPI, so every member inherits it, since the Grid leaves both off by default. The role also sends policy zone hits, security events, configuration changes, and WAPI sign-ins.

Each member sends these over TLS from its LAN interface to the data center's forwarders, and verifies them against the KESTREL root CA. The role writes the servers only when they differ, since the Grid cannot update a server's certificate in place.

Hosts may use only the Grid, and Azure DNS answers only the Grid's cloud appliances. Each query is therefore logged with the address of the workload that asked. The rule base denies encrypted resolution to outside resolvers, so none bypasses the Grid. During a data center loss, resolver syslog has no receiver.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS logging role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_logging) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enable-dns-logging.yml) | Real, in this repository |
| [The settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/dns-logging-settings.yml) | Real, in this repository |
| [The forwarders' DNS listener](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_syslog_inputs/default/inputs.conf), rendered from [the source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-022](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The query records in Splunk, and the Grid's logging settings | Notional, would exist in a live system |

## How It Was Verified

- The settings test confirms queries and responses are logged, the logs travel over TLS from the LAN interface to the DNS listener's port, and the server list carries the CA token. The test runs with ansible-lint in the Validate infrastructure workflow on every change.
- The WAPI fields the role sets were checked against the WAPI 2.13.7 reference.
