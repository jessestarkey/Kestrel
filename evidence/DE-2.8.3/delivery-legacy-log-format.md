# Delivery: Payload processing workstation legacy log format

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the workstation's vendor would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The payload processing workstation's vendor, under its support agreement |
| Delivered | The event log record layout for the workstation's current release, with a sample log of 200 records (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | DE-2.8.3 |

## What Was Delivered

The vendor described the workstation's event log in three parts. First, each record is one fixed-width line in ASCII, with no delimiter between fields. Second, the fields are the time as 14 digits in UTC, the host name in 16 characters, the user in 16 characters, a four-digit event code, a one-letter result, and free text to the end of the line. Third, the codes for sign-in, sign-out, software load, and configuration change are 0100, 0101, 0200, and 0300, and the results are S, F, and D.

The sample log carries one record of each code and result, which the translator's test cases follow.

## What It Allows KESTREL to Build

- The column layout and code table in `infra/network/ot-telemetry.yaml` (DE-2.8.3).
- The fixed-width parser in `infra/network/ot_normalize.py` and its test.

## Limits and Open Terms

- The layout covers the current release only. A new release is checked against the sample before it is loaded, under CMP Section 2.
- The vendor states that the log rolls over hourly and is never written to syslog, so the station's scheduled export is the only path off the workstation.
