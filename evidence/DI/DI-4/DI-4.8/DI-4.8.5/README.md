# DI-4.8.5: OT/ICS Vendor-Validated Patch Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#268](https://github.com/jessestarkey/Kestrel/issues/268) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-2 (partial) |

## What Was Done

A fleet patch register now records each OT update from the manufacturer's validation to its window. A patch needs the manufacturer's validation for that model, a trial on the spare station with the simulator, and a scheduled maintenance window. Urgent tiers may take an extra window within 30 days, and the rest wait for the baseline windows.

The first entry is notional. Station software 7.4.2 replaces 7.4.1 in the June baseline window, after a passed trial on the spare station. Each window ends with the station baseline check, the datalink test, the launcher self-test, and the sensor re-profile that VPMP Section 4 lists.

Items to confirm on a live system:
- The trial date and result on the spare station, recorded as 2029-02-16.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fleet patch register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/fleet-patches.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/check_fleet.py), with its test | Real, in this repository |
| [VPMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan), the record | Real, in this repository |
| [The station validation delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-4/DI-4.8/DI-4.8.5/delivery-station-validation.md) | Notional, a record of an outside delivery |

## How It Was Verified

- The fleet patch check confirms each patch has its validation, a passed trial, a Tuesday window, and the window checks the VPMP names.
- Its test rejects 16 broken registers and accepts the real one. The VPMP check passes.
