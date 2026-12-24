# ID-4.5.2: Window-Bound Access Request and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#154](https://github.com/jessestarkey/Kestrel/issues/154) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-5 (partial) |

## What Was Done

Each person who works in a window now needs a Fleet Maintenance Access request for that window, site, and change record. It names the devices, the work, each tool, and that tool's inspection. A member of KESTREL Fleet Operations Leads approves it before the window, and no one approves their own. A vendor engineer also needs an open Vendor Support Access request for the same window.

The window decision script refuses anyone whose request is unapproved, self-approved, for another window or site, missing a passed inspection, or a vendor without a support request.

Items to confirm on a live system:
- The service desk field IDs the register names for the request and the change record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The window decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance_window.py), with its test | Real, in this repository |
| [The maintenance window register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows.yaml), request | Real, in this repository |

## How It Was Verified

- The script's test refuses a self-approved, pending, uninspected, wrong-site, and vendor request without a case, and admits an approved one.
- The check confirms the approver group holds the vault approver role and that self-approval is off.
