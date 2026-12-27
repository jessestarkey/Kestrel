# NE-1.4.2: High-Risk Workload Isolation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.4](https://github.com/jessestarkey/Kestrel/issues/336) |
| Issue | [#338](https://github.com/jessestarkey/Kestrel/issues/338) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(21) (partial) |

## What Was Done

Tier 0, the DMZ, and the VDI spoke are each isolated behind their own managed interface. Tier 0 has its own segment at the data center and at the alternate site, reached only through Tier 0 rules.

Each mission team’s data lake zone is its own segment, reachable only from that team’s spokes and the ML training zone.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segment plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_segments.py), and [the test of broken plans](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_segments.py) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py), and [the test of broken rule bases](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_rulebase.py) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The segment check confirms no segment, spoke, or site range overlaps, and the high-risk classes and out-of-band networks are isolated. It also confirms each data lake zone is reachable only from its own team, and the rule base and hub agree with the plan. Its test rejects six broken plans. They run in the Validate infrastructure workflow.
