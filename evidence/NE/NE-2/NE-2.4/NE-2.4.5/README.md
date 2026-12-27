# NE-2.4.5: On-Premises Perimeter Firewall Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-2.4](https://github.com/jessestarkey/Kestrel/issues/380) |
| Issue | [#385](https://github.com/jessestarkey/Kestrel/issues/385) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(3) (partial) |

## What Was Done

A PA-Series pair fronts the data center’s ACI fabric, and the alternate site has its own firewall pair. Both are in Panorama’s `kestrel-hubs` device group, so they take the same shared rule base as the cloud hub.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `panorama` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/panorama) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py), and [the test of broken rule bases](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_rulebase.py) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| The pairs’ installation and cabling records, and their high-availability state in Panorama | Notional, would exist in a live system |

## How It Was Verified

- The Panorama root validates against the PAN-OS provider’s schema, and its tests confirm the rules are built in the file’s order, every allow carries the strict profile group, and every rule logs. They run in the Validate infrastructure workflow.
