# DI-3.5.3: Firmware Version and Patch-Level Baseline Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

The OT baseline register now records the approved firmware version and patch level for each OT device model. Each version comes from the manufacturer's signed release list, delivered under hardware and firmware provenance. Assets carries it as the approved firmware attribute on each model's object.

OT patching moves a device to this version, and drift detection compares each device's reported version against it. A new version is proved on the spares bench and approved through CMP Section 2 before any fielded device takes it. The CMP's baseline register now marks the firmware baseline built, held in this register and checked by its check.

Items to confirm on a live system:
- Each bench device's running firmware, read in its maintenance window and compared with the register.
- The approved firmware attribute on each model object in Assets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-baselines.yaml), firmware block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_baselines.py) | Real, in this repository |
| [The CMP baseline register](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/baselines.yaml), with the firmware baseline built | Real, in this repository |
| The approved firmware attribute in Assets | Notional, would exist in a live system |

## How It Was Verified

- The OT baseline check confirms every OT device class has a model, an approved version, and a patch level, recorded in Assets from a signed list that exists.
- It confirms CMP Section 4 states the baseline and the CMP's register marks it built.
- Its test rejects a model with no approved firmware and firmware recorded outside Assets.
