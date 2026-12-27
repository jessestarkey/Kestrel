# DI-1.3.1: Resource Organization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-02, on the demo clock |
| Story | [DI-1.3](https://github.com/jessestarkey/Kestrel/issues/193) |
| Issue | [#194](https://github.com/jessestarkey/Kestrel/issues/194) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | None directly, since the grouping supports the owner tag DI-1.3.2 defines |

## What Was Done

Every KESTREL asset sits in its one authorization boundary, recorded by placement under the KESTREL management group rather than by a tag. In the cloud, each spoke is one segment in one environment, in its own subscription, with resource groups named rg-<spoke>-<function>. In the data center each segment is an ACI endpoint group, and at the alternate site a firewall zone, as the segment plan lists.

Fleet equipment is grouped by operating site, and since it cannot carry tags, its tags are attributes on its inventory record. Ownership and policy therefore apply to whole spokes, segments, and sites rather than to one asset at a time.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tagging framework](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/tagging.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_tagging.py), and [its test of broken cases](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_tagging.py) | Real, in this repository |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults), version 0.13 | Real, in this repository |
| [Decision CCB-2027-031](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The groupings as they appear in the tenant and the inventory | Notional, would exist in a live system |

## How It Was Verified

- The tagging check confirms every landing zone root's tags are within the framework, each spoke's criticality matches its tier, and each mission spoke carries its payload vendor. A test proves six broken cases are rejected, and both run in the Validate infrastructure workflow on every change.
