# DI-4.9.1: Network Segmentation and Isolation Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [DI-4.9](https://github.com/jessestarkey/Kestrel/issues/272) |
| Issue | [#273](https://github.com/jessestarkey/Kestrel/issues/273) |
| Performed by | Fleet Operations, with the Platform Team and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

An unpatchable asset register now runs the compensating control baseline for each asset no fix can reach. It holds each asset to its own zone, which no other device class shares. Every conduit rule that touches the zone must belong to a conduit the asset names, and each carries one application, ahead of the firewall's final deny.

The payload processing workstation is the one entry, and it stays disconnected, since the AO closed CCSD tailoring action 3 without re-dating it (CCB-2027-168). Its conduits C4 and C6 stay built disabled. Fleet Operations validated the pattern on spare-gcs-01, which stood in the reserved zone behind the bench firewall for one bench window. The zone matrix matched the model there. That run is recorded as an internal exercise.

Items to confirm on a live system:
- The bench window's date and results, recorded as passed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The unpatchable asset register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/unpatchable.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/check_unpatchable.py), with its test | Real, in this repository |
| [The pattern validation record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-4/DI-4.9/DI-4.9.1/pattern-validation.md) | Notional, an internal exercise awaiting its bench date |
| [VPMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#4-otics-vendor-validated-remediation), no fix at all | Real, in this repository |

## How It Was Verified

- The check confirms the asset's zone holds no other class, that every rule touching it belongs to a named conduit, and that a disconnected asset's conduits are disabled.
- The ground segment root's test confirms every rule to the reserved zone is built disabled.
- The check's test rejects 20 broken copies of the register and its detections.
