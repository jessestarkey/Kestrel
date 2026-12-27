# ID-4.1.1: Platform-Defined Privileged Roles

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-18, on the demo clock |
| Story | [ID-4.1](https://github.com/jessestarkey/Kestrel/issues/133) |
| Issue | [#134](https://github.com/jessestarkey/Kestrel/issues/134) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-2(7) (partial), AC-6(5) (partial) |

## What Was Done

KESTREL catalogs the built-in privileged roles of each platform it administers: Entra ID, Azure, AKS, CyberArk, Splunk, and GitLab. Each role is either adopted, with the highest tier a holder may sit in and whether it administers, reads, or approves, or refused with its reason. Global Administrator, for example, is held only by the two break-glass accounts. The AKS Cluster Admin Role is refused because it lists a local credential that every cluster disables.

Every Entra and Azure role carries Microsoft's published role ID, checked against Microsoft's built-in role references on 2027-12-18. The catalog is held in [`roles.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), and the AMP Appendix's table is generated from it. Two needs that no built-in role fits are recorded for Custom Privileged Roles (ID-4.1.2) in Phase 2: running containment playbooks, and limiting a person to pipeline deployment of detection rules.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged role catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py), and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_roles.py) | Real, in this repository |
| [The AMP table builder](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/build_roles.py) | Real, in this repository |
| [AMP, Section 5 and the Appendix](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model), version 1.6 | Real, in this repository |
| [Decision CCB-2027-062](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The tenant's activated directory roles, and each platform's role list | Notional, would exist in a live system |

## How It Was Verified

- The role check confirms every refused role gives its reason, every Entra and Azure role carries a well-formed role ID, and every adopted role is held by a group. A test proves 21 broken baselines are rejected. Both run in the Validate infrastructure workflow on every change.
- The table builder's check fails if the AMP Appendix differs from the catalog.
