# NE-2.4.6: Firewall Policies and Filtering Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-2.4](https://github.com/jessestarkey/Kestrel/issues/380) |
| Issue | [#386](https://github.com/jessestarkey/Kestrel/issues/386) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(3) (partial) |

## What Was Done

The rule base allows only the documented flows, each by source and destination zone and address, application, and service, and denies everything else. Each allow rule carries the strict security profile group of antivirus, anti-spyware, vulnerability protection, URL filtering, and WildFire analysis.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py), and [the test of broken rule bases](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_rulebase.py) | Real, in this repository |
| [The `panorama` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/panorama) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The rule base check confirms every allow rule cites a documented flow, and dev/test reaches production only for F25. It also confirms nothing crosses the mission teams, outside traffic goes only to named destinations, and the last rule denies everything. Its test rejects nine broken rule bases. They run in the Validate infrastructure workflow.
- The Panorama root validates against the PAN-OS provider’s schema, and its tests confirm the rules are built in the file’s order, every allow carries the strict profile group, and every rule logs. They run in the Validate infrastructure workflow.
