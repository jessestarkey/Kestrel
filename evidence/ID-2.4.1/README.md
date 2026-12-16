# ID-2.4.1: Default Permissions

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Platform Team's Tier 0 administrators (Owen Pritchard and Lena Marsh) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

KESTREL set what an identity holds before any role is assigned, on each platform that grants something by default. AMP Section 4 already said a new identity may sign in and reach the training and rules of behavior pages and nothing else. The platforms' own defaults went further than that, so each was narrowed.

In Entra ID, the tenant's authorization policy now stops members from creating security groups or tenants, reading their devices' BitLocker keys, signing up for subscriptions, joining by verified email, and using self-service password reset. MSOL PowerShell is blocked. Registering applications was already off. Members still read the directory, since Microsoft warns that turning that off breaks the people pickers in other services. User consent to applications is left to the consent gate of Third-Party Application and SaaS Access Governance.

In Active Directory, no user may join a computer to the domain, since each joined computer is a new identity with no owner. Azure grants no role by default. GitLab's instance defaults take no sign-up, allow no public project, and give a new user no group or project.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-privileged access model](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml), with its default_permissions section | Real, in this repository |
| [The Entra root's authorization policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tenant.tf), built from that section, with [its plan test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/non-privileged.tftest.hcl) | Real, in this repository |
| [The directory role's machine account quota task](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/ad_structure/tasks/main.yml) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |
| The tenant's authorization policy and the GitLab Admin Area settings as applied | Notional, would exist in a live system |

## How It Was Verified

- [The non-privileged access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_non_privileged.py) fails if any default permission loosens, if user consent is set here instead of in its own outcome, or if the Entra root or the directory role stop building from the file.
- The OpenTofu plan test confirms the authorization policy the Entra root would PATCH carries every default permission and keeps the guest settings.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_non_privileged.py) proves the check rejects 24 broken copies of the two files, each for its own reason.
- Microsoft Graph's authorizationPolicy and defaultUserRolePermissions reference pages were read for each property name and Microsoft's warning about reading other users.
