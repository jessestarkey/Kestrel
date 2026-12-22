# CO-4.1.1: Privacy Program Charter and Policy Development

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer), Mei Hartigan |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log), with the program manager as the official accountable for privacy risk |
| Controls supported | PT-1 (full), PM-18 (full), PT-7(2) (full), PM-5(1) (full), AT-3(5) (full) |

## What Was Done

The privacy officer finished the charter and policy with program counsel. The charter sets the program at the Privacy Overlay's Low tier, which the CCSD sets, and bars any collection that describes how anyone exercises First Amendment rights. Its procedures sit beside the policy rather than following later.

The standing inventory of systems processing personal information is now held as data. It lists seven systems and makes one of them the only system of record for each of the PIA's five collections. It also names the systems and outside parties that receive each system's records, and the only outside recipient is the cyber defense service provider. The role-based privacy curriculum already exists in the training register, owned by the privacy officer.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy program record](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/program.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_program.py) and its test | Real, in this repository |
| [The Privacy Program Charter and Policy, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Program-Charter-and-Policy#1-privacy-policy-and-program-charter) | Real, in this repository |
| [The Privacy Impact Assessment record](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/pia.yaml) | Real, in this repository |
| The Jira Service Management Assets tags the inventory stands in for | Notional, would exist in a live system |

## How It Was Verified

- The check fails if a PIA collection has no system of record or two, or if a system holds a collection the PIA does not assess.
- It fails if records go to a party the PIA does not name.
- It fails if the charter lacks an approval or the First Amendment bar, or if its tier differs from the CCSD's.
- Its test rejects 25 broken copies, each for its own reason.
