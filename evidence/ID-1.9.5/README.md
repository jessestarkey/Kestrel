# ID-1.9.5: Access Review Outcome Actions

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(7) (partial), AC-6(7) (partial) |

## What Was Done

Every denied or undecided entitlement now becomes a removal in the instance's record. Entra ID removes denied members of the cloud privileged groups itself. IT Operations removes every other denial in Active Directory through the Access Request's removal, within five days of the close, and records the ticket.

A week later, the verify command reads a membership export and marks each removal verified once the subject is gone. It exits with an error for any subject still holding the access. The check fails a record whose removal lacks a ticket, was applied late, or is not verified, and any denial with no removal.

Items to confirm on a live system:
- The membership export the verify command reads, from IT Operations, at the first instance close in January 2029.

## Artifacts

| Artifact | Kind |
|---|---|
| [The record and verification script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access_reviews.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_access_reviews.py) | Real, in this repository |
| [The instance record template](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews/TEMPLATE.yaml) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#6-access-review), Section 6 | Real, in this repository |
| Removal tickets and membership exports | Notional, would exist in a live system |

## How It Was Verified

- The record test confirms a removed subject is verified and one still present is reported. The check test rejects a missing, late, unticketed, or unverified removal.
