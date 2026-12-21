# ID-1.9.1: Access Review Scope and Objectives

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the Platform Team running the tools |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2 (partial), AC-6(7) (partial) |

## What Was Done

KESTREL's access review register now defines nine campaigns, one for each row of AMP Section 6's table, plus the vault half of the privileged campaign. Each campaign names what it covers, its cadence, and its reviewer, and the AMP states what a completed review certifies. Namely, each person or workload still needs the access, holds the right role, and has had unused entitlements removed.

Every entitlement bundle in the catalog is reviewed by one campaign and no other, and every privileged group is in the privileged campaign. The scope review found four bundles no campaign covered: the platform operators, IT Operations, the Security Team analysts, and the program office. IT Operations and the platform operators now join the quarterly privileged campaign, and the other two join the semiannual team member campaign.

Items to confirm on a live system:
- That the ISSM confirms the scope at its first annual review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The access review register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_access_reviews.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_access_reviews.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#6-access-review), Section 6 | Real, in this repository |

## How It Was Verified

- The access review check fails if a campaign differs from its AMP row, a bundle sits in no campaign or in two, or a privileged group is in no review. Its test rejects each of these.
- It runs in the Validate infrastructure workflow.
