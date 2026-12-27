# DI-4.7.1: Passive Configuration State Capture

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [DI-4.7](https://github.com/jessestarkey/Kestrel/issues/260) |
| Issue | [#261](https://github.com/jessestarkey/Kestrel/issues/261) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

A fleet drift register now sets how each connected class of fleet equipment is read, and both of its paths are read-only. Between windows, the Guardian sensors' asset records give each device's firmware, where the traffic carries it, and the protocols it speaks. In each maintenance window, Fleet Operations exports each station's, launcher's, and terminal's settings with the manufacturer's tool, and the aircraft's loading tool reports its model package.

- Aircraft and ground segment switches have their firmware read from the traffic, since the sensors decode it there.
- Stations, launchers, terminals, and site services have their firmware read from the window export, since the sensors take it from a maintenance record.
- Every class has its protocols read passively, and the sensors never poll a device or host an agent.
- The ground segment firewall's configuration is the ground-segment root itself, so it is held as code rather than captured.

The manufacturers' export formats are recorded as a notional delivery.

Items to confirm on a live system:
- That Guardian's asset records carry the firmware version field the add-on maps, for the aircraft and the switches.
- That each manufacturer's export runs without a restart, as the delivery states.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fleet drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-drift.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_drift.py), with its test | Real, in this repository |
| [The OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml), with the drift findings input | Real, in this repository |
| [CMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks), fleet configuration drift | Real, in this repository |
| [The configuration export delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-4/DI-4.7/DI-4.7.1/delivery-configuration-exports.md) | Notional, a record of an outside delivery |

## How It Was Verified

- The check confirms every connected class in the OT device register has an entry, and that each passive attribute is one the sensors fingerprint from the traffic.
- It confirms an attribute the sensors take from a record is captured by the window export, which rides the zone model's window.
- Its test rejects 14 broken copies of the register and its detections.
