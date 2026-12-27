# DI-1.2.4: Discovery Coverage Validation Across OT Segments/Conduits

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DI-1.2](https://github.com/jessestarkey/Kestrel/issues/188) |
| Issue | [#192](https://github.com/jessestarkey/Kestrel/issues/192) |
| Performed by | Security Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A Splunk detection now raises any configured ground segment zone whose sensor has sent nothing for an hour. It compares the segment lookup with the sensor records in the ot index every 15 minutes. A silent sensor is no longer read as a quiet zone.

The detection leaves out the reserved payload workstation zone, which no sensor watches. The sensor check now requires the detection to exist, to read the ot index, and to leave out only the zones the register reserves.

Items to confirm on a live system:
- That every sensor sends at least one record an hour in a quiet zone, so the hour threshold raises no false alarm.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT coverage detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-coverage.yaml) | Real, in this repository |
| [The sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-sensors.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_sensors.py) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), passive monitoring | Real, in this repository |
| The detection running in Splunk Enterprise Security | Notional, would exist in a live system |

## How It Was Verified

- The sensor check passes, and its test now rejects 18 broken registers, two of them for this detection.
- The Splunk render check confirms the detection is rendered into the detections app.
