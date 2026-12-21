# RS-1.6.2: External Stakeholder and Authority Notification Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-6(3) (full) |

## What Was Done

Who tells each outside party, and what each may learn, is now decided in advance. The foreign disclosure officer notifies an affected partner nation within 24 hours after the AO, through the channel its agreement names. A vendor learns only the product and version, the indicators that touch it, and the behavior seen. It never learns CUI about KESTREL's missions or anything about other vendors.

The PSO and program counsel cleared these rules in advance, so nobody decides them under a deadline. Only the program manager speaks for KESTREL outside the reporting chain, after the public affairs officer reviews the statement. Nothing classified travels on any KESTREL channel.

Both partner nations named their incident points of contact for the notification clause. Neither agreement is countersigned yet, so the edge keeps their users out and nothing is released to them. As a result, no partner notice can be owed until each signature.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reporting register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml), disclosure section | Real, in this repository |
| [IRP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#3-reporting-notification-and-external-communications) | Real, in this repository |
| [The partner nations' incident points of contact](delivery-partner-nations.md) | Notional |

## How It Was Verified

- The reporting check confirms the partner notice matches each agreement's 24 hours, a vendor, a partner, and the press each have rules with who clears them, and IRP Section 3 names the same spokesperson.
- Its test rejects a partner notice slower than its agreement, no disclosure rules for a vendor, and a different spokesperson.
