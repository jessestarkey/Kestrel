# NE-1.4.3: Subnet Allocation and Segmentation Plan

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.4](https://github.com/jessestarkey/Kestrel/issues/336) |
| Issue | [#339](https://github.com/jessestarkey/Kestrel/issues/339) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7 (partial) |

## What Was Done

The allocation follows one notional plan: the cloud in 10.20.0.0/16, the data center in 10.10.0.0/16, and the alternate site in 10.30.0.0/16. The segment plan assigns each segment its range and boundary, and the CMP’s Section 8 documents it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segment plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_segments.py), and [the test of broken plans](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_segments.py) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The segment check confirms no segment, spoke, or site range overlaps, and the high-risk classes and out-of-band networks are isolated. It also confirms each data lake zone is reachable only from its own team, and the rule base and hub agree with the plan. Its test rejects six broken plans. They run in the Validate infrastructure workflow.
