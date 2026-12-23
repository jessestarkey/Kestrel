# Delivery: Badge Transactions from the PSO's Systems

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the PSO would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO, for the physical access control systems at the mission data center and both operating sites |
| Delivered | A feed of every badge transaction at a KESTREL area, posted from the PSO's head end to KESTREL's HTTP Event Collector, with its field list and a sample of 50 transactions (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, with the Platform Team |
| Unblocks | ID-1.10.3 |

## What Was Delivered

The PSO's head end now posts each transaction at a reader on a KESTREL area as one JSON record, within a minute of the badge swipe. Each record names the time in UTC, the DoD ID number on the card, the site, the area by KESTREL's area ID, the reader, the direction, and whether entry was granted or denied. The head end sends over the parent organization's connection under KESTREL-ISA-2027-04, which the PSO and the program amended to carry it, with a collector token the Platform Team issued.

- Transactions at readers outside KESTREL's areas are not sent.
- A denied swipe is sent, since repeated denials at one area are themselves worth reading.

## What It Allows KESTREL to Build

- The badge-events source in `infra/splunk/sources.yaml` and its parsing (ID-1.10.3).
- The two detections in `infra/splunk/detections/physical-logical.yaml`.

## Limits and Open Terms

- The head end buffers transactions for 24 hours if the collector is unreachable, so an outage longer than that loses records.
- The area IDs are mapped on the PSO's side, so a new KESTREL area needs the PSO to add it before its transactions arrive.
