# RC-1.5.2: Backup Policy Definition and Scope/Retention Standards

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

The three backup policies are now the program's standard, one for each recovery objective. Each states its guarantee as what a restore can count on: how old the restored point may be, where the locked copies sit, and for how long. Each also states that every backup captures the system's data, its configuration, and its runbook. The Contingency Plan's Section 4 lists each guarantee word for word, and the binding check fails when the two differ.

A fourth policy would need its own objective in the business impact analysis first, and the check refuses one. The Platform Team reviews the standard each year with the Contingency Plan.

## Artifacts

| Artifact | Kind |
|---|---|
| [`policies.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/policies.yaml) | Real, in this repository |
| [The binding check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/binding.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4, What each policy guarantees | Real, in this repository |

## How It Was Verified

- The binding check confirms each policy states its guarantee and captures, and that Section 4 states the same guarantee.
- Its test rejects a policy with no guarantee, a plan whose guarantee differs, and a fourth policy with no objective.
