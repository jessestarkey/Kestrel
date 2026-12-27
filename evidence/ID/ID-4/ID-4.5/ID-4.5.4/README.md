# ID-4.5.4: Maintenance Session Monitoring and Recording

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#156](https://github.com/jessestarkey/Kestrel/issues/156) |
| Performed by | Security Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-2 (partial) |

## What Was Done

Every session in a window is now recorded on one of three paths. A brokered session through the DMZ jump hosts is recorded by the session manager, and an ISSO may watch it live and end it. A session at the site's maintenance console is logged in the station's audit log. The firewall logs each launcher maintenance command by name.

Three Splunk detections raise maintenance outside the window and its extension hours, on the fleet operations watch. They cover a ground segment credential checkout or session, an addition to the maintainer group, and a software load or configuration change on a fleet device. Each reckons the UTC day and hour from the epoch time itself, so no time zone setting can shift the window.

Items to confirm on a live system:
- That the site's maintenance console writes each command to the station's audit log, once the fleet integrates.

## Artifacts

| Artifact | Kind |
|---|---|
| [The maintenance detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-maintenance.yaml) | Real, in this repository |
| [The maintenance window register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows.yaml), sessions | Real, in this repository |

## How It Was Verified

- The check confirms every detection tests the window's day and its hours through the extension, read from the zone model's schedules.
- It confirms the vault's Master Policy records every session.
- Its test rejects a detection that stops at the window's end and one off the fleet watch.
