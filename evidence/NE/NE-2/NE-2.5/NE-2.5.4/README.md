# NE-2.5.4: Outbound and Internal Flood Containment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [NE-2.5](https://github.com/jessestarkey/Kestrel/issues/389) |
| Issue | [#393](https://github.com/jessestarkey/Kestrel/issues/393) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5(1) |

## What Was Done

The zone protection profile on each spoke and site zone bounds the floods that zone can send, so no workload can flood the hub, another spoke, or ML Prod's endpoints. Every profile discards spoofed source addresses and checks IP options strictly.

Every access port of the data center fabric takes a storm control policy that shuts down a port flooding broadcast, multicast, or unknown unicast traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The denial-of-service register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ddos.yaml) | Real, in this repository |
| [The zone protection profiles](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) | Real, in this repository |
| [The storm control policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/main.tf) | Real, in this repository |
| [The denial-of-service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ddos.py) | Real, in this repository |

## How It Was Verified

- The panorama tests confirm every zone the rule base names has a profile that discards spoofed sources and limits every flood type, with rising thresholds.
- The aci tests confirm storm control shuts a flooding port down at a small share of its bandwidth.
