# ID-2.4.2: Platform-Defined Non-Privileged Roles

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Platform Team's Tier 0 administrators (Owen Pritchard and Lena Marsh) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(7) (partial) |

## What Was Done

KESTREL cataloged the built-in non-privileged roles of each platform its users reach: Entra ID, Azure, GitLab, Jira, and Confluence. Each role is adopted or refused, and every refusal gives its reason.

Nine roles are adopted. They include the Entra member and restricted guest roles, Azure's Desktop Virtualization User and Virtual Machine User Login for the desktops, GitLab's Reporter and Developer, and the Atlassian user and customer roles. Refused roles include Virtual Machine Administrator Login, which would make a desktop user a local administrator, and Storage Blob Data Reader, since people reach mission data only through the applications. Key Vault Secrets User is refused because the Key Vault role separation policy lets only a workload hold it.

Two needs have no built-in role: one team's products in the analyst portal and workbench, and one nation's releases through the partner API. Both are left for Custom Non-Privileged Roles in Phase 2, when those applications define their own roles.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-privileged access model](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml), with its platform_roles and gaps sections | Real, in this repository |
| [AMP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model) | Real, in this repository |
| [The AMP Appendix](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#appendix-reference-catalogs-and-configuration-data), Non-Privileged Role Catalog | Real, in this repository |

## How It Was Verified

- [The non-privileged access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_non_privileged.py) fails if an Entra or Azure role lacks its published ID, if a refused role gives no reason, or if an adopted role is held by no grant. It also fails if an adopted Azure role is one the Key Vault policy keeps from people.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_non_privileged.py) proves the check rejects 24 broken copies of the two files, each for its own reason.
- The Azure role IDs were read from Microsoft's built-in roles reference, and the Entra member and guest role IDs from the Graph authorizationPolicy reference. The AzureML Data Scientist role, which KESTREL does not adopt, was not checked.
