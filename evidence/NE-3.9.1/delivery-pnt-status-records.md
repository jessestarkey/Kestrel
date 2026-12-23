# Delivery: PNT Status Records

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the aircraft and ground equipment manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft and ground equipment manufacturer |
| Delivered | The PNT record layout the stations write, the receiver status fields the telemetry downlink carries, and the navigation error model's reported bounds (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations, with the Security Team |
| Unblocks | NE-3.9.1, NE-3.9.2, and NE-3.9.3 |

## What Was Delivered

The manufacturer delivered three things. First, the aircraft's GNSS receiver reports its status in the telemetry downlink once a second. The status carries the satellites used, the position dilution of precision, the mean and spread of carrier-to-noise density across tracked satellites, the gain control level, and the receiver's own jamming and spoofing flags. Second, the navigation system reports the jump in position, velocity, and clock since the last solution. It also reports the divergence between its GNSS and inertial solutions, with the bound its own error model predicts for that divergence.

Third, the station software writes two record types on its existing TLS syslog path to the IT/OT DMZ's relays.

- A `pnt` record for each aircraft on its datalink every 60 seconds, holding the worst value of each field over the minute, and one at once when its console alarm fires.
- A `pnt-time` record of its own every 60 seconds, holding its GNSS time's offset from the site's SyncServer and, while the conduit is up, from the data center's.

The receiver's flags take the values none, warning, and critical for jamming, and none and indicated for spoofing.

## What It Allows KESTREL to Build

- The record layout, indicators, and receiver flags in `infra/network/pnt.yaml` (NE-3.9.1).
- The divergence and time comparisons, which read the reported bounds rather than deriving them (NE-3.9.2).
- The PNT detections and the profile report in Splunk (NE-3.9.3).

## Limits and Open Terms

- The station's console alarm thresholds are the manufacturer's defaults until Fleet Operations aligns them with the register after the first profiles form.
- The manufacturer documents no command interface KESTREL may use on the receiver or the navigation system, and KESTREL builds none.
