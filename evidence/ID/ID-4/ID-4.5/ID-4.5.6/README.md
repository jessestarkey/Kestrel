# ID-4.5.6: Post-Maintenance Access Review and Audit

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#158](https://github.com/jessestarkey/Kestrel/issues/158) |
| Performed by | Security Team (ISSO), with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(2) (partial), AC-2(6) (partial), MA-2 (partial), MA-5 (partial) |

## What Was Done

An ISSO now reviews each window within one business day after it closes, and files the record beside the register. The review checks five things: every session was by an approved maintainer, on an approved device, and inside the window or its extension. It also confirms the group was emptied at the close and each retrieved credential changed. Each deviation opens a finding to Fleet Operations and feeds the next window's scheduling and approval.

The first record, WIN-2029-0001, covers the bench window. ISSO Kendra Voss's review found no deviation.

Items to confirm on a live system:
- The review date and the session times, once the bench window runs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The first window record](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows/WIN-2029-0001.yaml) | Notional, an internal exercise awaiting its bench date |
| [The window decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance_window.py), review | Real, in this repository |
| [The maintenance window check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_maintenance_windows.py) | Real, in this repository |

## How It Was Verified

- The check runs the review over every filed record and fails when the deviations it finds differ from the ones the ISSO recorded.
- It confirms the reviewer is an appointed ISSO.
- Its test rejects a record with a session past the window and one with a credential left unchanged.
