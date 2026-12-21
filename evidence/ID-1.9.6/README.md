# ID-1.9.6: Automated Access Review Campaign Generation and Reminders

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2 (partial) |

## What Was Done

Campaigns are now generated from the register, since the Entra root builds every recurring review from it. A new bundle group joins its campaign in the same change that adds it.

Entra ID reminds reviewers halfway through an instance and has no escalation of its own, as Microsoft's documentation states. A daily play therefore lists every KESTREL review in progress, counts its undecided items, and lets the record script choose the day's actions. On day 4 the reviewer group gets a service desk reminder, on day 10 its escalation contact gets an issue, and on day 13 the ISSM does.

Items to confirm on a live system:
- That the play reads the definitions and counts through Microsoft 365 DoD Graph, run by the Platform Team before the first instance opens on 2029-01-04.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reminder and escalation play](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/escalate-access-reviews.yml) | Real, in this repository |
| [The record and verification script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access_reviews.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_access_reviews.py) | Real, in this repository |
| [The recurring access reviews](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/access-reviews.tf) and [their OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/access-reviews.tftest.hcl) | Real, in this repository |
| The scheduled job in Ansible Automation Platform | Notional, would exist in a live system |

## How It Was Verified

- The record test confirms each scheduled day sends one action to the right recipient, and nothing goes to an instance with no undecided items.
- ansible-lint passes on the play.
