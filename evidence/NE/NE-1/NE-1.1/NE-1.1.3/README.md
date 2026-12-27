# NE-1.1.3: Network Resource Configuration Governance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.1](https://github.com/jessestarkey/Kestrel/issues/323) |
| Issue | [#326](https://github.com/jessestarkey/Kestrel/issues/326) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3 (partial) |

## What Was Done

A rule change is a merge request to the rule base with a second reviewer from the Platform Team. A change to the shared rule base also goes to the Configuration Control Board before it merges. The pipeline applies the merged file through Panorama, and nothing is changed on a firewall directly.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The protected branch and code owner settings on the network repository, and the first rule change’s merge request | Notional, would exist in a live system |

## How It Was Verified

- The CMP’s Section 8 records the process, and the Configuration Control Board approved it in decision CCB-2027-011.
