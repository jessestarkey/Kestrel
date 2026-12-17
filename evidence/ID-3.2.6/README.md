# ID-3.2.6: Non-Person Entity Account Recertification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(3) (partial) |

## What Was Done

Every six months each owning team recertifies its non-person entities. The register names each team's attester and sweeps Entra ID, Active Directory, CyberArk, GitLab, and the service desk.

A recertification record follows the template, and the check fails once a cycle passes its due date without a record. The first cycle is due by 2028-09-30, and each closes within 14 days.

Items to confirm on a live system:
- Each attester confirms their team's list, owned by each owning team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity governance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/npe-governance.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_npe_governance.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_npe_governance.py) | Real, in this repository |
| [The recertification record template](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/recertification/TEMPLATE.yaml) | Real, in this repository |
| The completed recertification records | Notional, would exist in a live system |

## How It Was Verified

- The governance check passes, and reports 25 entities due for recertification. Its test rejects a cadence over 184 days and a team with no attester.
