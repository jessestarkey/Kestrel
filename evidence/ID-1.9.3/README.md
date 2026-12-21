# ID-1.9.3: Access Review Setup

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

The Entra root now builds one recurring Entra ID access review for each group a campaign covers, 27 in all, from the register. The azuread provider has no access review resource, so each definition is posted to Microsoft Graph. Each review scopes one group's transitive members, names its reviewer group and the ISSM as fallback, and recurs each quarter or half year from 2029-01-04.

Entra ID cannot apply a decision to a group synchronized from Active Directory, as Microsoft's documentation states. Only the five cloud privileged groups therefore apply their own decisions. The vault campaign reads the CyberArk Safe Members export the AMP reconciliation already takes, and the VDI pools keep their access packages' quarterly reviews.

Verified against Microsoft Learn: the accessReviewScheduleDefinition and accessReviewScheduleSettings property names, the group scope and reviewer queries, the rule on synchronized groups, and access review availability in Azure Government.

Items to confirm on a live system:
- That the 27 definitions post under Microsoft 365 DoD Graph, and that a review of a PIM for Groups group includes its eligible members, by the Tier 0 administrators before 2029-01-04.

## Artifacts

| Artifact | Kind |
|---|---|
| [The recurring access reviews](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/access-reviews.tf) and [their OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/access-reviews.tftest.hcl) | Real, in this repository |
| [The access review register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_access_reviews.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_access_reviews.py) | Real, in this repository |
| The applied review definitions in the tenant | Notional, would exist in a live system |

## How It Was Verified

- The Entra root tests confirm every scope group has a review, each lasts 14 days and denies undecided access, and only cloud groups apply decisions.
- The access review check holds the Entra root to the register.
