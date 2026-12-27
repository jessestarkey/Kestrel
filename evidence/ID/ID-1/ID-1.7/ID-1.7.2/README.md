# ID-1.7.2: Entitlement Lifecycle Workflows

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-16, on the demo clock |
| Story | [ID-1.7](https://github.com/jessestarkey/Kestrel/issues/32) |
| Issue | [#34](https://github.com/jessestarkey/Kestrel/issues/34) |
| Performed by | IT Operations, with each team's lead |
| Approved by | Configuration Control Board, through AMP version 1.8 |
| Controls supported | AC-2 (partial) |

## What Was Done

A person now gains a bundle only through an Access Request in Jira Service Management. The request records the requester, the bundle, a justification, and the approver. It also records who provisioned the access, and it cannot start until training and the rules of behavior acknowledgment are complete.

The bundle's approver decides, whether a team lead, a product owner, or the ISSM, and IT Operations then provisions. The workflow approves before it provisions, and the request refuses a provisioner who is also the approver of record. IT Operations staff are approved by the ISSM, since their own team provisions every other bundle.

A change of role or team removes the old bundle in the same request as the new one. A departure removes every bundle within 24 hours, under AMP Section 4.

For the VDI host pools, a member of an allowed bundle requests the pool's access package with a justification, and the pool's approver group decides. The assignment lasts 180 days. The approvers review every member each quarter, and anyone left undecided loses access.

## Artifacts

| Artifact | Kind |
|---|---|
| [The request workflow](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml) | Real, in this repository |
| [The VDI access package policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/entitlements.tf) | Real, in this repository |
| [AMP version 1.8](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model), Section 5 | Real, in this repository |
| The Access Request type in the service desk and its completed requests | Notional, would exist in a live system |

## How It Was Verified

- [The entitlement check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_entitlements.py) fails if any approver is IT Operations, the workflow provisions before it approves, or a request lacks its prerequisites. It also fails if a role change or departure keeps access, or the VDI packages drift from the Entra root's duration and quarterly review. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_entitlements.py) breaks each rule.
- The Entra root's OpenTofu tests confirm every assignment expires after 180 days, undecided members lose access, and a pool's approvers cannot request it.
- Both run in the Validate infrastructure workflow.
