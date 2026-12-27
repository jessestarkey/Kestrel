# CO-3.2.1: External Audit Request/Notification Intake Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-3.2](https://github.com/jessestarkey/Kestrel/issues/1598) |
| Issue | [#1599](https://github.com/jessestarkey/Kestrel/issues/1599) |
| Performed by | Dana Whitfield, program manager, with Marcus Oyelaran, ISSM |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The program manager received the notice of cyber readiness inspection CRI-2030-014 on 2030-02-11 and opened the intake record that day. The record names the body, its authority, the scope, the period, and every deadline.

The program manager confirmed receipt and the points of contact on 2030-02-21, ahead of 2030-02-25. Priya Raman, ISSO, holds the daily on-site role, with Tomás Herrera, ISSO, as alternate.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inspection notice](delivery-notification-cri-2030-014.md), with [its data](delivery-notification-cri-2030-014.yaml) | Notional, delivered by the team and filed unchanged |
| [The intake and points of contact record](intake-cri-2030-014.md) | Real, in this repository |
| The Jira intake record EXT-101 | Notional |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails an intake missing its body, authority, scope, accountable person, or coordinator, or a points of contact confirmation sent after its date.
