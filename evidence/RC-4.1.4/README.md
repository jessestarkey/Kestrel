# RC-4.1.4: Contingency Roster and Contact Information

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team lead, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2 (partial) |

## What Was Done

The contingency roster names who fills each role the plan depends on. They are the recovery coordinator, the restore team, Tier 0 recovery, the alternate site and telecommunications liaisons, the fleet's operations authority, and the authority to declare fallback. Every role has a backup who is not its primary, so no role rests on one person.

Each person is reached at any hour by two methods that need no identity provider: the paging service, which carries only an incident ID and severity, and a government phone on the printed call tree. Email, Microsoft Teams, and the service desk are never how a contingency role is reached. Names and numbers stay in the printed roster beside each copy of the plan, updated each quarter and whenever someone changes, so neither the register nor the page carries them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 2 | Real, in this repository |
| [The roster in the contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check.py) and its test | Real, in this repository |
| The printed roster and call tree at each site | Notional |

## How It Was Verified

- The contingency check confirms every role is filled with a distinct backup, people are reached at any hour by two methods that need no identity provider, and Section 2's table matches the register.
- Its test rejects an unfilled role, a backup who is the primary, one method, email as a method, business hours only, and a table that differs.
