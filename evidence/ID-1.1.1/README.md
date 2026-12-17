# ID-1.1.1: Identity Assurance Level Determination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with Marcus Oyelaran (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-12 (partial) |

## What Was Done

Each identity population now has an Identity Assurance Level set from what a proofing failure in that population would cost. Government and performer staff, operators, administrators, CSSP analysts, and penetration testers are all IAL3, since every one of them reads CUI or can change what KESTREL fields. Vendors and, from Phase 3, partners are IAL2, because their access is limited to one support case or to products released to their own nation.

The levels already stood in AMP Section 1. They now live in the enrollment register as well, with the reason for each and the sign-in population each uses, so a check holds the plan and the register together. A CAC route can only be IAL3, since DoD proofs every CAC holder in person. DoD's delivery of the CAC issuance path, recorded with this activity, confirms that the level rests on proofing KESTREL does not perform.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [AMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |
| [The DoD CAC issuance delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID-1.1.1/delivery-dod-cac.md) | Notional, labelled as such |

## How It Was Verified

- [The enrollment check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_enrollment.py) fails if a CAC holder is proofed below IAL3, any route rests on proofing KESTREL performs, a status lacks a sponsor or an address of record, or the AMP states a different level or trigger. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_enrollment.py) proves it rejects 32 broken copies of the register, each for its own reason.
- The check also confirms every population signs in through a population the authentication policy defines.
- It runs in the Validate infrastructure workflow.
