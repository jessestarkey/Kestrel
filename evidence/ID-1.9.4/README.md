# ID-1.9.4: Access Review Evaluations

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the Platform Team running the tools |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6(7) (partial), AC-2 (partial) |

## What Was Done

Each instance now stays open 14 days, shows Entra ID's recommendation from recent sign-ins, and requires a justification for every approval. Access a reviewer leaves undecided is denied at the close. When an instance closes, the record script builds its record from Graph's decision items, so every keep, revoke, and undecided item is kept.

The record template holds each decision's subject, entitlement, reviewer, and justification. The check fails a record with a keep lacking a justification, a self-review, or an instance open longer than 14 days. It also fails once a closed instance's record is overdue, so a skipped review cannot pass unseen.

Items to confirm on a live system:
- The first quarterly instances' records, by each campaign's reviewers, due 2029-01-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The record and verification script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access_reviews.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_access_reviews.py) | Real, in this repository |
| [The instance record template](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews/TEMPLATE.yaml) | Real, in this repository |
| [The access review register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_access_reviews.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_access_reviews.py) | Real, in this repository |
| Completed instance records | Notional, the first falls due 2029-01-30 |

## How It Was Verified

- The record test builds a record from a sample of Graph decision items and confirms each decision is kept. The check test rejects eight broken records and an overdue one.
