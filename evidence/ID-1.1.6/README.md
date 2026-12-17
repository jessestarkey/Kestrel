# ID-1.1.6: Re-Proofing Triggers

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

Six events send an identity back through proofing and binding. Moving into an operator or administrator role, a reissued credential on a new identity record, a return after more than 12 months, a partner agreement's renewal, a changed name or citizenship, and a changed affiliation or personnel category each re-proof the person. The last trigger is new, because a performer who becomes a government employee changes every mark the access model relies on.

The personnel sync detects the changes in the extract and the returns, disables the account, and flags it with the reason until the person is bound again. The card binding playbook catches a card on a new identity record by its DoD ID number. A role change or an agreement renewal is caught by its own request.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) | Real, in this repository |
| [AMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |

## How It Was Verified

- The enrollment check fails if a trigger in the register is not stated in AMP Section 1, or the return period differs.
- [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_personnel_sync.py) confirm a name change and a citizenship change flag the account, a team change does not, and a return after more than 12 months does.
