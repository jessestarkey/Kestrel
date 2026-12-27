# DI-1.1.1: Asset Inventory Record

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-12, on the demo clock |
| Story | [DI-1.1](https://github.com/jessestarkey/Kestrel/issues/182) |
| Issue | [#183](https://github.com/jessestarkey/Kestrel/issues/183) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-8 (partial), CM-8(1) (partial) |

## What Was Done

Jira Service Management Assets is KESTREL’s one inventory, with object types for cloud subscriptions, cloud resources, servers and workstations, network devices, and software products. Every asset carries the six required tags as attributes.

The reconciler keeps the record current. It adds assets discovery finds for the first time, updates those whose attributes changed, and marks as retired any asset discovery no longer finds.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inventory schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) and [the inventory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check.py) | Real, in this repository |
| [The reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/reconcile.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_reconcile.py) | Real, in this repository |
| [The sample discovery and inventory exports](https://github.com/jessestarkey/Kestrel/tree/main/infra/inventory/fixtures) the test runs on | Notional sample, filed here to show its content |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults) | Real, in this repository |
| [Decision CCB-2027-014](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The Assets object schema as configured, and its first full import | Notional, would exist in a live system |

## How It Was Verified

- The inventory check confirms the schema’s required attributes match the tags the spoke module validates and Azure Policy requires.
- The reconciler’s test confirms a new database is added, a changed vault is updated, an unchanged network is left alone, and a machine no longer discovered is retired. They run in the Validate infrastructure workflow.
