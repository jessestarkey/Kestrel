# CO-4.1.2: Privacy Roles and Responsibilities Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer), Mei Hartigan |
| Approved by | The program manager, Dana Whitfield, by letter, and the Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-19 (full), PT-1 (full), PM-18 (full), AT-3(5) (full) |

## What Was Done

The program manager appointed Mei Hartigan as privacy officer by letter APPT-2028-001. The letter is filed in the appointment register beside the ISSM and ISSO letters, so PM-19 rests on a signed appointment without a second register. It gives the role half of a full-time position in the program management line and lists the decisions the role holds. The Governance Program Charter's roles table now says the program manager appoints the privacy officer by letter.

Each record in the inventory names its data steward, and each steward is the one the charter's steward table names. The IT Operations lead stewards account, partner, and service desk records. The Security Team lead stewards telemetry, and the Data Team lead stewards imagery of people. The roles that need role-based privacy training are scoped in the training register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy program record](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/program.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_program.py) and its test | Real, in this repository |
| [The appointment register](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/register.yaml) and [letter APPT-2028-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-1.3.2/APPT-2028-001.md) | Real, in this repository |
| [The Privacy Program Charter and Policy, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Program-Charter-and-Policy#2-privacy-roles-and-responsibilities) | Real, in this repository |
| [The Governance Program Charter, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#2-governance-roles-responsibilities-and-appointments) | Real, in this repository |

## How It Was Verified

- The privacy program check fails if the privacy officer's letter is missing, not current, for someone else, or signed by anyone but the program manager.
- It fails if the role has no stated time, or if a steward differs from the charter's steward table.
- The appointment check now reads the privacy officer from the charter's roles table and requires a current holder.
