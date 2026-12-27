# DE-2.8.3: Legacy System Log Format/Protocol Translation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [DE-2.8](https://github.com/jessestarkey/Kestrel/issues/1172) |
| Issue | [#1175](https://github.com/jessestarkey/Kestrel/issues/1175) |
| Performed by | Security Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Two legacy formats now have translators. The site holdover time reference logs in BSD syslog with no year, so the translator infers the year from the receipt time. The payload processing workstation writes a fixed-width log, whose column layout came from the manufacturer.

The workstation is not connected. Its translator is built and tested now, and it deploys only if the AO re-dates CCSD tailoring action 3. Its intermediary would be the station's scheduled export over conduit C4, which the register names so a broken export shows as silence.

Items to confirm on a live system:
- That the fixed-width layout in the manufacturer delivery matches a log taken from the workstation on the bench.
- That the time reference keeps the BSD syslog format after its next firmware update.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml), legacy section | Real, in this repository |
| [The translator](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot_normalize.py), fixed_width and rfc3164 parsers | Real, in this repository |
| [The legacy log format delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DE/DE-2/DE-2.8/DE-2.8.3/delivery-legacy-log-format.md) | Notional, a record of an outside delivery |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), OT telemetry | Real, in this repository |

## How It Was Verified

- The translator test parses a fixed-width line, a BSD syslog line across the year boundary, and a short line kept as unparsed.
- The OT telemetry check confirms the legacy layout names its source, its intermediary conduit, and its deployment condition.
