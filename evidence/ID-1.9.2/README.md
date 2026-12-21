# ID-1.9.2: Access Review Assignments

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the Platform Team running the tools |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6(7) (partial) |

## What Was Done

Each scope group of each campaign now names its reviewer group, usually the bundle's approver from the entitlement catalog. Fleet Operations' operations lead reviews the operators and OT maintainers, each mission team's product owner reviews its analysts, and the ISSM reviews the privileged groups. The register also names an escalation contact for each reviewer group, and the ISSM replaces any reviewer missing from the directory.

No one may review their own access, and the instance check fails any record where a subject reviewed itself. Developers are reviewed by the team leads' group as a whole, since the catalog keeps one developer group per team.

Items to confirm on a live system:
- The reviewer groups and their members in Active Directory, owned by IT Operations, before the first instance opens on 2029-01-04.

## Artifacts

| Artifact | Kind |
|---|---|
| [The access review register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_access_reviews.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_access_reviews.py) | Real, in this repository |
| The reviewer group object IDs in [the Entra root variables](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/kestrel.auto.tfvars) | Real, in this repository |
| The reviewer groups in the directory | Notional, would exist in a live system |

## How It Was Verified

- The access review check fails if a reviewer group has no object ID or escalation contact, or a record holds a self-review. Its test rejects each case.
