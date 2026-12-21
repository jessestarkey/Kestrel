# RS-1.2.1: Organize Team Structure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(11) (full) |

## What Was Done

KESTREL's response team now exists as data that a check holds to the IRP. The team register names the eight roles in IRP Section 1, each with its holder and the authority it carries, word for word as the IRP's table states them.

The register lists the responders. The ISSM and the three ISSOs come from the appointment register, and a check fails if a current appointment is missing or a listed person holds none. Four security analysts, Notional names, hold the security-analyst bundle. The analysts stand a weekly primary rotation, the ISSOs a weekly backup rotation, and the ISSM the escalation step.

The register also records which responders can be admitted to each facility, since a responder who cannot enter a facility cannot be sent there. The IL5 cloud needs four, the data center four, and the alternate site and each operating site two. The escalation path runs from the analyst to the ISSO, then the ISSM, then the program manager, with the flight authority for any fleet action.

Writing the register showed that IRP Section 1 said the Security Team staffs two ISSOs, while the appointment register holds three. The section now says three, and the check holds the two together.

Items to confirm on a live system:
- That the paging service's primary and backup rotations hold the people this register lists.

## Artifacts

| Artifact | Kind |
|---|---|
| [The response team register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/team.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_team.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_team.py) | Real, in this repository |
| [IRP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#1-team-structure-authorities-and-resourcing) | Real, in this repository |
| The facility access lists for the operating sites and the alternate site | Notional, would exist in a live system |

## How It Was Verified

- The team check confirms the roles match IRP Section 1, every current ISSM and ISSO appointment is listed, every facility has its minimum of admitted responders, and each rotation has its minimum members.
- Its test rejects 18 broken copies, including a missing appointment, a too-small rotation, a facility too few can enter, and staffing the IRP states differently.
