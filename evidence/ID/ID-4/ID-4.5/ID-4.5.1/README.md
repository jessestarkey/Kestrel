# ID-4.5.1: Maintenance Window Scheduling and Change Coordination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#153](https://github.com/jessestarkey/Kestrel/issues/153) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-2 (partial) |

## What Was Done

A maintenance window register now sets one window a week for each operating site and the spares bench, Tuesday from 02:00 to 06:00 UTC. It is the zone model's schedule, which the firewall's brokered maintenance rule, the launcher's maintenance commands, the fleet fixes, and the credential rotation platform all use. Each window opens against an approved change record. The site's shift lead records on that record that no aircraft is airborne, and the window does not open without it.

Credential rotation, fleet fixes, configuration exports, and certified model packages ride the same window, so a station is disturbed once a week. AMP Section 10 now states the schedule and every rule below it.

The first window was run on the bench as an internal exercise, recorded as WIN-2029-0001.

## Artifacts

| Artifact | Kind |
|---|---|
| [The maintenance window register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_maintenance_windows.py), with its test | Real, in this repository |
| [The first window record](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows/WIN-2029-0001.yaml) | Notional, an internal exercise awaiting its bench date |
| [AMP Section 10](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), OT maintenance windows | Real, in this repository |

## How It Was Verified

- The check confirms the firewall rule, the launcher commands, the fleet fixes, and the rotation platform's days and hours all match the window.
- It confirms every operating site and the bench are scheduled, and every piece of riding work names a file that exists.
- Its test rejects 23 broken copies of the register, its detections, and the window record.
