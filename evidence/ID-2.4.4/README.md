# ID-2.4.4: Non-Privileged Group Access Control (GBAC) Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Platform Team's Tier 0 administrators (Owen Pritchard and Lena Marsh) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(7) (partial), AC-3 (partial) |

## What Was Done

KESTREL bound each of the fourteen entitlement bundles to the platform roles it holds, and the scope of each. A bundle reaches a role only through its own Active Directory group, so the entitlement catalog and the role baseline describe the same groups.

Team membership is part of every grant. A team's bundle reaches only its own GitLab group, Jira project, and Confluence space, apart from three shared scopes: the shared mission reports, the service desk portal, and read access to the pipeline templates. Desktop roles name one host pool, and only bundles that may request that pool's access package hold them. Bundles kept from the shared reports, such as the CSSP and partners, do not reach them. Partners reach only the partner API.

Penetration testers hold no standing grant, since each engagement's own group reaches only the systems its rules of engagement name.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-privileged access model](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml), with its grants section | Real, in this repository |
| [The entitlement catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml), which names each bundle's group | Real, in this repository |
| [AMP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model) | Real, in this repository |
| Each group's role assignments in GitLab, Jira, Confluence, and Azure Virtual Desktop | Notional, would exist in a live system |

## How It Was Verified

- [The non-privileged access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_non_privileged.py) fails if a bundle has no grant entry, if a grant holds a role that is not adopted, or if a team's bundle reaches another team's resource. It also fails if a bundle holds a host pool it may not request, if a bundle kept from the shared reports reaches them, or if a partner reaches anything but the partner API.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_non_privileged.py) proves the check rejects 24 broken copies of the two files, each for its own reason.
