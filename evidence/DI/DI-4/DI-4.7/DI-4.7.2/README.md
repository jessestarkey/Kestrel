# DI-4.7.2: Drift Alerting and Operator Notification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [DI-4.7](https://github.com/jessestarkey/Kestrel/issues/260) |
| Issue | [#262](https://github.com/jessestarkey/Kestrel/issues/262) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

A drift comparison now runs on the IT/OT DMZ's relays every 15 minutes over each device's latest capture on each path. It compares four things against the baselines the repository holds.

1. Firmware, against the approved version in the OT baseline register.
2. Protocols, against the applications the zone model's active conduits carry for the device's zone.
3. The aircraft's model package, against the certified packages the edge release path publishes.
4. Each hardening setting, against the value its manufacturer's guide sets.

A device unread for a day passively, or for eight days by export, is also a finding. Each finding is written onto the OT schema as a configuration-drift record, with the expected and observed values. Two Splunk detections raise drift and unread devices on the fleet operations watch, where the shift lead and the Security Team's on-call analyst decide them. Nothing pushes a setting back to a device, and the ot index keeps SOAR from acting.

Items to confirm on a live system:
- That the relays forward the comparison's records as the kestrel:ot:event sourcetype, as they do the normalizer's.

## Artifacts

| Artifact | Kind |
|---|---|
| [The drift comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot_drift.py), with its test | Real, in this repository |
| [The fleet drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-drift.yaml) | Real, in this repository |
| [The fleet drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-drift.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_drift.py), with its test | Real, in this repository |
| [The OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml), with the configuration-drift event type and its fields | Real, in this repository |

## How It Was Verified

- The comparison's test finds each of nine kinds of drift once, and finds nothing on a bench at its baseline.
- The drift check confirms the findings use a schema event type and fields, go to the fleet watch, and change nothing.
- The telemetry check confirms the detections compare only schema fields and write no records.
