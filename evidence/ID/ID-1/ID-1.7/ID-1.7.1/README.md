# ID-1.7.1: Entitlement Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-16, on the demo clock |
| Story | [ID-1.7](https://github.com/jessestarkey/Kestrel/issues/32) |
| Issue | [#33](https://github.com/jessestarkey/Kestrel/issues/33) |
| Performed by | IT Operations, with each team's lead |
| Approved by | Configuration Control Board, through AMP version 1.8 |
| Controls supported | AC-2 (partial) |

## What Was Done

KESTREL now has one entitlement bundle for each of the 14 user roles in the system description. Each bundle is an Active Directory group scoped to its team, and it names what it grants and who approves it. Roles that span teams, such as software developers, get one group for each team.

Only an imagery analyst's bundle reaches Mission Team 1's raw collection, and only a signals analyst's bundle reaches Mission Team 2's. Every other bundle reaches no raw collection, so no bundle spans both payload vendors' data. Privileged groups stay in the privileged role catalog and are never part of a bundle.

Approving an AI agent's actions is itself an entitlement. UAS operators approve the mission-planning agent's drafts, and each team's developers approve the coding agent's merge requests.

The VDI host pools are the one cloud-only resource a role needs. Each pool's Entra group is granted only through an Entra ID Governance access package in a single catalog, so the five pools have five packages.

## Artifacts

| Artifact | Kind |
|---|---|
| [The entitlement catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml) | Real, in this repository |
| [The VDI access packages](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/entitlements.tf) | Real, in this repository |
| [AMP version 1.8](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model), Section 5 and the Appendix | Real, in this repository |
| The bundle groups in Active Directory and the access packages in the tenant | Notional, would exist in a live system |

## How It Was Verified

- [The entitlement check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_entitlements.py) fails if a role in the system description has no bundle or more than one, or a bundle reaches another mission team's raw collection. It also fails if a bundle names a privileged group, or an acting AI use case has no single bundle approving its actions. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_entitlements.py) breaks each rule.
- The Entra root's OpenTofu tests confirm each pool has one access package policy, approved and limited to the named bundle groups.
- Both run in the Validate infrastructure workflow.
