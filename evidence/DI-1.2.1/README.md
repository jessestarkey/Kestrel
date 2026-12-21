# DI-1.2.1: Passive Sensor/Tap Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial), CM-8(3) (partial) |

## What Was Done

The sensor register places a Nozomi Guardian sensor on the spares bench. It listens on a SPAN session of every bench port, and its management port is registered in the OT device register. One sensor per operating site is planned for Phase 3, each on a SPAN session of every zone's VLAN on the site's core switch.

No sensor can disturb a device. Capture ports hold no address, so the sensor cannot transmit onto the network it watches. Smart Polling, Guardian's separately licensed active querying, is neither licensed nor enabled, and no Arc agent runs. Every sensor runs the HIGH security profile, the lowest that shows every learned-behavior alert the conduit detection reads.

The bench sensor is also held as prohibited in the containment register, like every other fleet device. CMP Section 11 describes the placement.

Items to confirm on a live system:
- The bench SPAN session and the sensor's throughput on its capture port, on Guardian's network interfaces page.
- That Smart Polling is absent from the sensor's license.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-sensors.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_sensors.py), with its test | Real, in this repository |
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml), with the bench sensor | Real, in this repository |
| [The CMP, Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), passive monitoring | Real, in this repository |
| The bench sensor and its SPAN session | Notional, would exist in a live system |

## How It Was Verified

- The sensor check confirms no sensor can query a device, every sensor listens on a SPAN session or a tap, and every live zone at each site is watched.
- It confirms the bench sensor exists in Phase 2 on a registered device's port.
- Its test rejects 16 broken registers, among them Smart Polling enabled, an inline sensor, and a zone left unwatched.
