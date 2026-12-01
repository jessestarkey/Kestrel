# NE-1.1.2: Firewall Standardization and Routing Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.1](https://github.com/jessestarkey/Kestrel/issues/323) |
| Issue | [#325](https://github.com/jessestarkey/Kestrel/issues/325) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial) |

## What Was Done

The approved rule base is one file. Every allow rule names the data flows it carries, its applications, and its zones, and the last rule denies everything else. The routing baseline is the circuit and BGP design from NE-2.1, and the hub’s gateway routes.

The CMP’s Section 8 documents the baseline’s properties, which the check tests.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py), and [the test of broken rule bases](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_rulebase.py) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The rule base check confirms every allow rule cites a documented flow, and dev/test reaches production only for F25. It also confirms nothing crosses the mission teams, outside traffic goes only to named destinations, and the last rule denies everything. Its test rejects nine broken rule bases. They run in the Validate infrastructure workflow.
