# NE-1.4.1: Network Topology Design

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.4](https://github.com/jessestarkey/Kestrel/issues/336) |
| Issue | [#337](https://github.com/jessestarkey/Kestrel/issues/337) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7 (partial) |

## What Was Done

KESTREL’s macro segments are the hub, the ten cloud spokes, the data center’s ACI endpoint groups, the alternate site’s firewall zones, the IT/OT DMZ, and the ground segment’s OT zones. Each sits behind a named managed interface.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segment plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_segments.py), and [the test of broken plans](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_segments.py) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The segment check confirms no segment, spoke, or site range overlaps, and the high-risk classes and out-of-band networks are isolated. It also confirms each data lake zone is reachable only from its own team, and the rule base and hub agree with the plan. Its test rejects six broken plans. They run in the Validate infrastructure workflow.
