# DI-1.2.3: Passive Discovery-to-Inventory Reconciliation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DI-1.2](https://github.com/jessestarkey/Kestrel/issues/188) |
| Issue | [#191](https://github.com/jessestarkey/Kestrel/issues/191) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial), CM-8(3) (partial) |

## What Was Done

An hourly reconciler now compares the sensor asset export with the OT device register and Fleet Operations records. Each device is matched, unmanaged, not seen, or drifted. An unmanaged device opens a Fleet Operations ticket and alerts the Security Team, since it is either unrecorded equipment or an impostor.

A registered device unseen for 24 hours at a watched site is reported. Firmware drift is computed only where the sensor register says the traffic carries firmware, and otherwise the named maintenance record is used. The reconciler writes Ground segment device records keyed by hardware address and Aircraft records keyed by tail number.

Items to confirm on a live system:
- The field names of the console's's asset export the reconciler reads.
- That the inventory sync runs the reconciler each hour with the Fleet Operations records it names.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/ot_reconcile.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_ot_reconcile.py) | Real, in this repository |
| [CMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults), asset inventory | Real, in this repository |
| The hourly reconciliation runs and their tickets | Notional, would exist in a live system |

## How It Was Verified

- The reconciler test passes 12 cases, covering each category, a stale observation, an unwatched site, and an excluded class.
