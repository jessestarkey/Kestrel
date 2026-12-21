# Delivery: Station link health record format

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the ground station's manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft and ground station manufacturer |
| Delivered | The station's link health record format, its alarm configuration guide, and its syslog over TLS settings (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | NE-2.8.3 |

## What Was Delivered

The manufacturer documented the record each station writes when a datalink indicator crosses its threshold. The record is JSON with a UTC time, the station's name, the aircraft's tail number, the link, and the value of every indicator. Its six indicators are carrier lock loss, bit error rate, signal-to-noise drop, frame rejections, tag failures, and replay rejections. Tag and replay counts include those the aircraft reports in its telemetry.

The alarm configuration guide shows how to set each indicator's threshold on the operator console. The syslog settings send the records over TLS to a named collector, which KESTREL points at the IT/OT DMZ's relays.

## What It Allows KESTREL to Build

- The monitoring section of `infra/network/datalinks.yaml`, with a threshold for each indicator (NE-2.8.3).
- The `station-link-health` source in Splunk, parsed as `kestrel:station:link`, and the two datalink detections.

## Limits and Open Terms

- The field names are the manufacturer's. They are confirmed on the spare station's first records, and the detections change if they differ.
- The station keeps no record below the thresholds, so Splunk sees only crossings, not the link's baseline.
