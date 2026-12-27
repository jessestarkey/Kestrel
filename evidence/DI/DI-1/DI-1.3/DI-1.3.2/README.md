# DI-1.3.2: Tagging Framework

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-02, on the demo clock |
| Story | [DI-1.3](https://github.com/jessestarkey/Kestrel/issues/193) |
| Issue | [#195](https://github.com/jessestarkey/Kestrel/issues/195) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-8(4) |

## What Was Done

The [tagging framework](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/tagging.yaml) defines the six required tags, with each one's meaning and allowed values. They are the owning team, which carries the CM-8(4) owner, segment, environment, classification, criticality, and end of support. End of support is the date the vendor stops security updates, and a managed service the provider keeps current records service-managed. Mission spokes also carry the payload vendor whose data rights govern them, so the vendor split can be checked from the inventory alone.

Criticality follows the recovery tiers the SADD and the Contingency Plan set, each with its recovery objectives. Six landing zone roots had carried a tier that disagreed with those plans. The mission and ML Prod spokes and the DMZ became tier 2, and ML Dev/Test tier 3. The VDI spoke stays tier 1 for its admin pool, which the Contingency Plan's restoration order now names. The SADD's list of Tier 1 services gains the admin pool at its next revision.

**Amended 2028-01-08.** Under CCB-2027-076, a seventh required tag, exposure, records whether unauthenticated or untrusted parties can reach the asset from a public network. The cloud hub and the DMZ are public, and every other segment is internal. The inventory schema, the spoke module, Azure Policy, and the inventory query require it, and the tagging check confirms each root against its segment. The VPMP reads it to place findings in their tiers.

**Amended 2028-01-10.** Under CCB-2027-081, the criticality tag became two tags, making eight required tags. Mission criticality takes the four threat model ratings and is the worse of what an outage and a wrong output would do. The recovery objective, `4h`, `24h`, or `7d`, comes from outages alone and sets backups. The tagging check now confirms both against each root's segment, and its test rejects eleven broken cases.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tagging framework](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/tagging.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_tagging.py), and [its test of broken cases](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_tagging.py) | Real, in this repository |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults), version 0.13 | Real, in this repository |
| [Contingency Plan, restoration order](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), version 0.2 | Real, in this repository |
| [Decision CCB-2027-031](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The tags on each resource, and the attributes on each inventory record | Notional, would exist in a live system |

## How It Was Verified

- The tagging check confirms every landing zone root's tags are within the framework, each spoke's criticality matches its tier, and each mission spoke carries its payload vendor. A test proves six broken cases are rejected, and both run in the Validate infrastructure workflow on every change.
