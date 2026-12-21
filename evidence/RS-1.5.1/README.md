# RS-1.5.1: Incident Notification Channel Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-6 (partial), IR-6(1) (full) |

## What Was Done

Every channel a responder or stakeholder is reached on is now recorded and bound to the rotation or role it serves. The paging service delivers each page by push and text message, then by voice after half its window. All three require acknowledgment, so a page is not just a notification.

The rotations are the team register's primary, backup, and escalation rotations, and a team lead group pages the lead of the team that owns the asset. Mail from Jira Service Management to the Security Team's role address carries only the record's link and is never the only channel. The CSSP's operations center is notified at declaration, and the secure phone is the path when the rest fail.

Each severity's route sets an acknowledgment window and what happens when it passes. An unacknowledged page is sent again and escalates to the next step on its own, and after two windows the CSSP's watch officer calls the on-call analyst.

The paging service configured KESTREL's account from this register, which the delivery record describes. The register's routes are word for word the paging routes in IRP Section 2's severity table, and the check reads them as the IRP does.

Items to confirm on a live system:
- That a test page on each channel reaches every rotation member and is acknowledged, recorded on this record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The notification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/notification.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_notification.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_notification.py) | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), paging | Real, in this repository |
| [The paging service's rotations, policies, and page API](delivery-paging-service.md) | Notional |

## How It Was Verified

- The notification check confirms each route matches IRP Section 2's window and paging route, every paging channel requires acknowledgment, and the primary rotation has at least two paging channels.
- Its test rejects a window that differs from the IRP, a paging channel without acknowledgment, mail carrying incident detail, and a team with no lead to page.
