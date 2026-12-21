# DI-3.5.2: Compensating Control Baseline Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

The OT baseline register now defines the compensating control baseline for a device that cannot be hardened at all. It has five controls, and all must be in place before such a device connects. These are a zone of its own, only the conduits the zone model names for that zone, and passive monitoring of the zone. The other two are virtual patching at the ground segment firewall and application allow-listing on the device.

Each control points at what holds it: the reserved zone, conduits C4 and C6, the Guardian sensor register, the firewall baseline, and the allow-listing license. Today the baseline applies only to the payload processing workstation, which connects only if the AO re-dates CCSD tailoring action 3. Any other device that cannot reach a current baseline takes the same set, recorded under its class first.

Items to confirm on a live system:
- None in Phase 2, since no device under this baseline is connected.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-baselines.yaml), compensating block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_baselines.py) | Real, in this repository |
| [The CMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks), assets that cannot be hardened | Real, in this repository |

## How It Was Verified

- The OT baseline check confirms all five controls exist and point at a zone no other class shares, conduits that reach that zone, the sensor register, the firewall baseline, and a license in the register.
- It confirms the baseline applies to the classes marked compensating and no others, each with its reason.
- Its test rejects a dropped control, a shared zone, a conduit that misses the zone, and an unmarked class.
