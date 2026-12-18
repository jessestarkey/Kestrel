# RK-2.1.2: Threat Intelligence Analyst Function/Roles Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-16 (partial) |

## What Was Done

The threat intelligence analyst is now defined by position rather than by name. The position sits in the Security Team, and the ISSM is accountable for it and sets its tasking. The register states plainly that it takes half of one security analyst position, since that analyst also stands in the on-call rotation and KESTREL funds no more.

The position produces the monthly threat brief, the threat landscape register, the threat assessments for the risk register, and the vetting of every inbound indicator. It needs a Secret clearance to work with the cleared point of contact, and fluency in ATT&CK, ATT&CK for ICS, ATLAS, STIX, and TAXII. It reads KESTREL only through the Security Readers group and trains under the security operations curriculum each year.

KESTREL staffs the function itself. The CSSP's analysts cover leave and surges under its service agreement, working to KESTREL's requirements, so the program keeps the tasking. The ISSM names the holder in writing, and a change of holder changes nothing else in the charter.

## Artifacts

| Artifact | Kind |
|---|---|
| [The analyst function in the threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_threat_intel.py) | Real, in this repository |
| [The Risk Management Program Charter's analyst function](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#3-threat-intelligence-program-charter) | Real, in this repository |
| The ISSM's written naming of the holder | Notional |

## How It Was Verified

- The threat intelligence check confirms the function names its team, accountable role, staffing model, share of a position and why, skills, clearance, access through known groups, training curriculum, and tasking.
- Its test rejects a missing accountable role, an unknown staffing model, a half position with no reason, access through a group the baseline lacks, and a curriculum that does not exist.
