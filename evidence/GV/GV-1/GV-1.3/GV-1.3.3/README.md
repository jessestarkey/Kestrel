# GV-1.3.3: Appointment Letter Renewal/Update on Personnel Change

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-04, on the demo clock |
| Story | [GV-1.3](https://github.com/jessestarkey/Kestrel/issues/1356) |
| Issue | [#1359](https://github.com/jessestarkey/Kestrel/issues/1359) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Dana Whitfield, program manager |
| Controls supported | None of its own, since it keeps the letters behind PM-2 current |

## What Was Done

A change to a holder's position, the boundary, or the authority, and every departure, triggers a change. Until Deprovisioning-on-Termination Automation (`ID-1.8.2`) carries the personnel trigger, the program manager's office opens a Jira issue to the ISSM the day a change is known. The appointing official reissues the letter within 10 business days, and a departing holder's letter ends on their last day. An interim letter keeps a role from sitting vacant.

No change has occurred since the letters were issued. The check's test works one through: an ISSO departs, and another's letter is reissued the same day to cover the fleet as an interim appointment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Appointment Letter Template](https://github.com/jessestarkey/Kestrel/wiki/Appointment-Letter-Template), version 1.0 | Real, in this repository |
| [The appointment register](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/register.yaml) and [its builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/build.py), which writes the charter's table | Real, in this repository |
| [The appointment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/test_check.py) | Real, in this repository |
| [Decision CCB-2027-053](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The appointment check passes on the register. Its test builds a sound sample, the real register with a departure and a same-day reissue, which passes, and thirteen broken versions, which each fail for their own reason. Both run in the Validate infrastructure workflow on every change, with a check that the filed letters and the charter's table match the register.
- The check rejects a reissue more than 10 business days after its change, and a superseded letter with no change recorded. It also rejects a departure that does not end on the last day, and a role left with no current holder.
