# DI-1.1.5: Software License and Usage Restriction Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-12, on the demo clock |
| Story | [DI-1.1](https://github.com/jessestarkey/Kestrel/issues/182) |
| Issue | [#187](https://github.com/jessestarkey/Kestrel/issues/187) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-10 (full) |

## What Was Done

The license register records each of the 33 contracts’ license metric, quantity, how usage is measured, and owner. Open source products take their license from their SBOMs, and Packer, which is source-available, has its terms recorded. Every one of the 171 products in the Security Implementation Plan’s catalog is accounted for.

Peer-to-peer file sharing software is prohibited, enforced by application allow-listing, the shared firewall rule base, and Defender for Endpoint. The register is reviewed each quarter, and the first cycle is [#1631](https://github.com/jessestarkey/Kestrel/issues/1631), due 2027-11-01.

## Artifacts

| Artifact | Kind |
|---|---|
| [The license register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/licenses.yaml), with notional quantities | Notional sample, filed here to show its content |
| [The inventory schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) and [the inventory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check.py) | Real, in this repository |
| [The test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check.py) | Real, in this repository |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults) | Real, in this repository |
| [Decision CCB-2027-014](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The first review cycle, [#1631](https://github.com/jessestarkey/Kestrel/issues/1631), created by [`tools/github/recurring.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| The contracts themselves, and each product’s usage report | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every catalog product falls under a contract, open source, source-available terms, or government furnishing, and that the register was reviewed this quarter. It also confirms no firewall rule allows a prohibited peer-to-peer application.
- Its test rejects six broken registers. They run in the Validate infrastructure workflow.
