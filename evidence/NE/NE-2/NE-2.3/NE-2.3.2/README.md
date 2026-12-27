# NE-2.3.2: Service Firewall Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-2.3](https://github.com/jessestarkey/Kestrel/issues/376) |
| Issue | [#378](https://github.com/jessestarkey/Kestrel/issues/378) |
| Performed by | Platform Team, with each service's owner |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(11) (partial) |

## What Was Done

Each service firewall's rules are now written down as the sources it admits, and a check ties every source to the code that lets it through. A source is admitted in one of two ways. A subnet in the service's own spoke reaches the private endpoint inside the spoke, under the spoke's NSG. A source outside the spoke reaches it only where a rule base allow rule carries it for a named flow.

No service's firewall admits an IP range, a subnet through a service endpoint, or a trusted Azure service, apart from the flow log account's recorded exception. The firewall rules therefore reduce to default deny plus the private endpoint, and the register states which workloads reach each endpoint:
- Each spoke vault admits its own spoke, the key import host for F42, and both sites' PAWs for F50.
- The Event Hubs export and the security workspace admit the data center's monitoring segment for F47.
- The PostgreSQL servers and the Confluence share admit only Platform Prod's AKS cluster.
- The evidence repository admits Platform Prod.
- The backup store admits the data center's backup repository for F20 and Confluence's backup job for F49.

The check fails when a source names a subnet its spoke lacks, or a flow no allow rule carries into the service's spoke. It also fails when any firewall rule resource, such as a PostgreSQL firewall rule, appears in the code.

However, the register traces each source to the NSG or the rule base rather than to a rule on the service itself. Microsoft's PostgreSQL documentation says its firewall rules govern public traffic only, so a private endpoint is admitted by the network path. Only the vault endpoints have their own NSG rules. For the other services, the spoke NSG admits its subnets to the whole endpoint subnet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service firewall register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-firewalls.yaml), `admits`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_service_firewalls.py) and its test | Real, in this repository |
| [The shared rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) and [the spoke NSG rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nsg-rules.yaml) the sources trace to | Real, in this repository |
| Each service's effective network settings in the portal | Notional |

## How It Was Verified

- The check's test proves 13 broken setups are rejected, including a firewall admitting an IP range, a source no rule carries, a subnet the spoke lacks, and a firewall rule resource.
- Microsoft's private link pages for PostgreSQL flexible server and Event Hubs IP filtering were read for how each firewall treats private endpoint traffic.
