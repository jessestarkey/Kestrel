# NE-3.5.3: Dangling DNS Records Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

A reconciler now finds DNS records whose target is gone. The hourly inventory sync runs a new Resource Graph query for every address and host name a live cloud resource answers on, and takes the Grid's IPAM export of the addresses in use on premises. It also exports every record in KESTREL's zones from the Grid and Azure DNS. The reconciler flags two kinds of record:

1. An address record pointing at an address no live resource holds.
2. An alias pointing at a provider-hosted name, such as one under usgovcloudapi.net, that no live resource answers on, since anyone who creates a resource with that name then answers for KESTREL's.

It follows aliases within KESTREL's own zones, so a chain ending at a dangling record is reported at each record in it. A record kept for a resource still being built is listed with its ticket and date, and reported again once that date passes. Each finding names Resource Decommissioning Governance as its route, where the owning team retires the record. Inventory claims stay with that outcome.

Items to confirm on a live system:
- The hourly sync runs the query and the reconciler and opens a ticket per finding, owned by the Platform Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dangling_dns.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_dangling_dns.py), with [notional sample exports](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/fixtures/dangling-dns) | Real, in this repository |
| [The live target query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/dns-targets.kql) | Real, in this repository |
| [CMP, Section 12, DNS and Email Authentication Architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#12-dns-and-email-authentication-architecture) | Real, in this repository |
| Each hourly run's findings and tickets | Notional, would exist in a live system |

## How It Was Verified

- The reconciler's test proves eleven cases on the sample exports, among them a record for a deleted endpoint, an alias to a deleted storage account, an alias chained to a dangling record, a held record skipped until its date, and an alias loop.
