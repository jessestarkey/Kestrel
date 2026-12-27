# RS-2.4.2: Business Impact Scoring Integration into Incident Prioritization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RS-2.4](https://github.com/jessestarkey/Kestrel/issues/1244) |
| Issue | [#1246](https://github.com/jessestarkey/Kestrel/issues/1246) |
| Performed by | Security Team, with IT Operations |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The criticality rating already reached the incident record through enrichment and set a severity floor, but the default for an unrated asset differed between systems. The inventory export gave an unrated asset Enterprise Security's lowest priority, while the enrichment and the severity model treated it as mission-essential. The export now uses the same default, so an untracked system is never scored at the lowest level.

A check now holds the chain together. Every level maps to an Enterprise Security priority and a severity floor, and every rating in the register is a valid level. The order holds across levels, and the unrated default matches in all three places. The enrichment reads the inventory and passes the rating to the severity step. The IRP's Section 2 now states the default and traces to this activity.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inventory export to Enterprise Security](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets_export.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_assets_export.py) | Real, in this repository |
| [The criticality feed check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_criticality_feed.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_criticality_feed.py) | Real, in this repository |
| [The IRP](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Section 2 | Real, in this repository |
| The asset priority as Enterprise Security reads it on a live search head | Notional, confirmed on a live system |

## How It Was Verified

The export test confirms an unrated asset takes high priority and is marked unrated. The check passes, and its test rejects eight broken copies, among them an unmapped level, an inverted order, and a default set to the lowest level. It also rejects an enrichment that does not read the inventory, and an IRP that drops the default.
