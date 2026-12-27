# NE-1.1.1: Centralized Policy Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.1](https://github.com/jessestarkey/Kestrel/issues/323) |
| Issue | [#324](https://github.com/jessestarkey/Kestrel/issues/324) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial) |

## What Was Done

Panorama is the one control point for every firewall’s policy. Its `kestrel-hubs` device group holds the cloud hub’s VM-Series pair, the data center hub’s PA-Series pair, and the alternate site firewall, and the pipeline applies the shared rule base to it over F35.

Each operating site’s ground segment firewall keeps its own rule set in Fleet Operations’ repository, since its conduit is a separate boundary.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `panorama` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/panorama) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py), and [the test of broken rule bases](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_rulebase.py) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Panorama’s committed configuration and the firewalls’ running policy | Notional, would exist in a live system |

## How It Was Verified

- The Panorama root validates against the PAN-OS provider’s schema, and its tests confirm the rules are built in the file’s order, every allow carries the strict profile group, and every rule logs. They run in the Validate infrastructure workflow.
