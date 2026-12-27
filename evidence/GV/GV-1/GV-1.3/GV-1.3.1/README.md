# GV-1.3.1: Appointment Letter Template Development

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-04, on the demo clock |
| Story | [GV-1.3](https://github.com/jessestarkey/Kestrel/issues/1356) |
| Issue | [#1357](https://github.com/jessestarkey/Kestrel/issues/1357) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Dana Whitfield, program manager |
| Controls supported | PM-2 (partial) |

## What Was Done

The template fixes the fields every letter carries: the person, the role, the part of the KESTREL boundary it covers, the authority it confers, the responsibilities accepted, and the effective date. It carries both the appointing official's signature and the appointee's acknowledgment, since a letter is not in force until the appointee signs. It also sets how letters are issued, tracked, and reissued.

The program manager approved it as owner of the Governance Program Charter's Section 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Appointment Letter Template](https://github.com/jessestarkey/Kestrel/wiki/Appointment-Letter-Template), version 1.0 | Real, in this repository |
| [The appointment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/test_check.py) | Real, in this repository |
| [Decision CCB-2027-053](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The appointment check passes on the register. Its test builds a sound sample, the real register with a departure and a same-day reissue, which passes, and thirteen broken versions, which each fail for their own reason. Both run in the Validate infrastructure workflow on every change, with a check that the filed letters and the charter's table match the register.
- The check fails if the template drops any field the SADD requires, including the covered boundary and the appointee's signature.
