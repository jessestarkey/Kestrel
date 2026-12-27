# GV-5.7.3: ATO Condition/POA&M Closure Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-04, on the demo clock |
| Story | [GV-5.7](https://github.com/jessestarkey/Kestrel/issues/1472) |
| Issue | [#1475](https://github.com/jessestarkey/Kestrel/issues/1475) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-089](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6 (partial) |

## What Was Done

Three of the authorization's five conditions rest on known weaknesses, so the ISSM opened the POA&M's first three items:
- **POAM-2028-001**, Medium: the CSSP's VDI pool shares its address range with the other pools, from CCB-2027-070's open finding. Due 2028-06-30, for condition C1.
- **POAM-2028-002**, High: US Gov Arizona holds none of the rebuild prerequisites, from RC-3.3's entry in SIP 0.28. Due 2028-12-31, for condition C2.
- **POAM-2028-003**, Medium: six cryptographic uses name no validated module, from CCB-2027-084. Due 2028-12-31, for condition C3.

The other two conditions need no item. One closes each of the board's open conditions to confirm a design on a live system. The other sends the AO the monthly report.

The authorization check reads the POA&M rather than keeping a second list. It fails a condition whose item does not exist or is scheduled to finish after the condition is due, and any open condition past its due date. The monthly POA&M review now checks each condition and escalates to the AO any slip that would reach a condition's due date.

Since the POA&M now holds items, the OSCAL POA&M is built from the register for the authorization package. It is validated against NIST's OSCAL 1.1.2 schema and loaded with compliance-trestle in CI.

## Artifacts

| Artifact | Kind |
|---|---|
| [The POA&M register](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/poam.yaml) and [its wiki page](https://github.com/jessestarkey/Kestrel/wiki/Plan-of-Action-and-Milestones) | Real, in this repository |
| [The OSCAL POA&M](https://github.com/jessestarkey/Kestrel/blob/main/docs/07-poam/kestrel-poam.oscal.json) and [its build](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/oscal.py) | Real, in this repository |
| [The monthly POA&M review's scope](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| The items in eMASS | Notional |
