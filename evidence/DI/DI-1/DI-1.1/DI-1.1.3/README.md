# DI-1.1.3: Unsanctioned Cloud Account and Landing-Zone Bypass Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-12, on the demo clock |
| Story | [DI-1.1](https://github.com/jessestarkey/Kestrel/issues/182) |
| Issue | [#185](https://github.com/jessestarkey/Kestrel/issues/185) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-8(3) (partial) |

## What Was Done

A Resource Graph query finds every subscription in KESTREL’s tenant outside the KESTREL management group. Each one opens a ticket, and the Platform Team either enrolls it under the landing zone, where it inherits KESTREL’s policy, or decommissions it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The unsanctioned subscription query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/unsanctioned-subscriptions.kql) | Real, in this repository |
| [The reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/reconcile.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_reconcile.py) | Real, in this repository |
| [The sample discovery and inventory exports](https://github.com/jessestarkey/Kestrel/tree/main/infra/inventory/fixtures) the test runs on | Notional sample, filed here to show its content |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults) | Real, in this repository |
| The query’s scheduled runs and any tickets it opens | Notional, would exist in a live system |

## How It Was Verified

- The reconciler’s test confirms a trial subscription outside the management group is reported, and a subscription inside it is not. They run in the Validate infrastructure workflow.
