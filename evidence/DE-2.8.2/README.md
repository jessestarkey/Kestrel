# DE-2.8.2: Telemetry Normalization to Common Schema for SIEM Ingestion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DE-2.8](https://github.com/jessestarkey/Kestrel/issues/1172) |
| Issue | [#1174](https://github.com/jessestarkey/Kestrel/issues/1174) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Every ground segment record now lands in Splunk on one schema, sourcetype kestrel:ot:event in the ot index. The schema names eleven required fields, eight event types, and four actions. Its field names follow the Common Information Model, though the sourcetype claims no data model until its tags are built.

A translator maps each station line onto the schema. It names the device from the OT device register by host name and then by hardware address, never by address alone. A line it cannot read is still forwarded as an unknown event carrying the hash of the raw line, so nothing is dropped.

Items to confirm on a live system:
- That the stations emit the structured data element the station parser reads, under the private enterprise number in the register.
- That the props stanza parses the translator output timestamps to the millisecond on the indexers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml), schema section | Real, in this repository |
| [The translator](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot_normalize.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_ot_normalize.py) | Real, in this repository |
| [The Splunk renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py), the kestrel:ot:event props stanza | Real, in this repository |
| The translator running on the DMZ relays | Notional, would exist in a live system |

## How It Was Verified

- The translator test passes 11 cases, including an unregistered device, a hardware address match, and an unreadable line kept with its hash.
- The OT telemetry check confirms every station event and result maps to a schema value.
