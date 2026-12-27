# GV-1.3.2: Appointment Letter Issuance and Tracking

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-04, on the demo clock |
| Story | [GV-1.3](https://github.com/jessestarkey/Kestrel/issues/1356) |
| Issue | [#1358](https://github.com/jessestarkey/Kestrel/issues/1358) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Dana Whitfield, program manager, for the ISSM letter, and Marcus Oyelaran, ISSM, for the ISSO letters |
| Controls supported | PM-2 (partial) |

## What Was Done

The charter's appointment register still read "To be appointed" for the ISSM and the ISSOs, although the program manager appointed Marcus Oyelaran as ISSM by letter on 2026-12-14, before Phase 1. He has acted under it since, so the register, not the appointment, was missing. The letter is now filed, and the register is generated from a register file that the check holds to the charter.

On 2027-12-03, the ISSM appointed three ISSOs by letter. Priya Raman covers the IL5 cloud, Tomás Herrera the data center and the alternate site, and Kendra Voss the fleet and OT. Each signed the acknowledgment the same day. The POA&M check now accepts a closure only from an ISSO whose letter was in force on the closure date.

## Artifacts

| Artifact | Kind |
|---|---|
| The filed letters, [APPT-2026-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2026-001.md), [APPT-2027-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2027-001.md), [APPT-2027-002](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2027-002.md), and [APPT-2027-003](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2027-003.md) | Real, in this repository, standing in for the signed scans |
| [The appointment register](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/register.yaml) and [its builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/build.py), which writes the charter's table | Real, in this repository |
| [Governance Program Charter, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#2-governance-roles-responsibilities-and-appointments), version 0.3 | Real, in this repository |
| [The appointment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/test_check.py) | Real, in this repository |
| [Decision CCB-2027-053](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The signed letters and the Jira register | Notional |

## How It Was Verified

- The appointment check passes on the register. Its test builds a sound sample, the real register with a departure and a same-day reissue, which passes, and thirteen broken versions, which each fail for their own reason. Both run in the Validate infrastructure workflow on every change, with a check that the filed letters and the charter's table match the register.
- The check confirms the ISSM's letter is signed by the program manager and each ISSO's by the ISSM whose letter was in force that day, and that every letter's copy is filed.
- The POA&M test now rejects a closure by someone with no ISSO appointment and one dated before the ISSO's letter took effect.
