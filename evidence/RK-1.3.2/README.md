# RK-1.3.2: Risk Owner Assignment and Status Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

Every entry is assigned to one named person. Owen Pritchard holds the Platform Team's four, Kendra Voss the Security Team's two, Jordan Ellery the threat model coverage risk, and Marisol Vega, IT Operations lead, the PostgreSQL risk. Each owner records their own status updates, and the ISSM does not sweep the register on their behalf. A risk on a supplier or an inherited control is escalated to the party that owns it, with the record that carries it there, rather than assigned to whoever is nearest.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_register.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_register.py) | Real, in this repository |
| [The Risk Register procedure](https://github.com/jessestarkey/Kestrel/wiki/Risk-Register), with tables written by [register_report.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register_report.py), Section 2 | Real, in this repository |

## How It Was Verified

- The check fails when an owner is a team, when anyone but the owner records an update, when an open entry has gone 35 days without one, and when a risk the program cannot own is not escalated.
- Its test confirms each of these is rejected.
