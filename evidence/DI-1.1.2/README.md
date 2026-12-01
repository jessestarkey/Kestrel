# DI-1.1.2: Asset Discovery

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-12, on the demo clock |
| Story | [DI-1.1](https://github.com/jessestarkey/Kestrel/issues/182) |
| Issue | [#184](https://github.com/jessestarkey/Kestrel/issues/184) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-8(2) (partial), CM-8(3) (partial) |

## What Was Done

Discovery feeds the inventory from three sources: Azure Resource Graph hourly for every cloud resource, Defender for Endpoint’s device inventory for every server and workstation, and the Cisco APIC for the data center’s network devices.

An asset discovered without every required tag is flagged as unmanaged, and a ticket goes to its owning team.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cloud resource query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/cloud-resources.kql) | Real, in this repository |
| [The reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/reconcile.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_reconcile.py) | Real, in this repository |
| [The sample discovery and inventory exports](https://github.com/jessestarkey/Kestrel/tree/main/infra/inventory/fixtures) the test runs on | Notional sample, filed here to show its content |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults) | Real, in this repository |
| The hourly sync job’s runs, and the Defender and APIC feeds’ exports | Notional, would exist in a live system |

## How It Was Verified

- The reconciler’s test confirms a storage account missing four of its tags is flagged as unmanaged, with the missing tags named. They run in the Validate infrastructure workflow.
