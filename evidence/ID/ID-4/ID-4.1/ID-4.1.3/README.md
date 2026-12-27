# ID-4.1.3: Privileged Group Access Control (GBAC) Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-18, on the demo clock |
| Story | [ID-4.1](https://github.com/jessestarkey/Kestrel/issues/133) |
| Issue | [#136](https://github.com/jessestarkey/Kestrel/issues/136) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-3(7) (partial), AC-6(5) (partial), AC-6(10) (partial) |

## What Was Done

KESTREL grants privileged roles only through 26 groups, each tied to its tier, owning team, surfaces, and means of activation. The surfaces are the cloud tenant, the hub, each spoke, each spoke cluster, the data center, the alternate site, the PKI and HSMs, the vault, the security monitoring platform, and the ground segment. In the cloud, a team administers only spokes it owns, and only once it runs its own production spoke, so the Data Team holds no cloud role. Tier 0 groups hold only the named Tier 0 administrators, Owen Pritchard and Lena Marsh.

The Security Team and the CSSP hold read and audit roles, apart from the endpoint responder, logging administrator, and detection content exceptions. The containment playbook exception waits for Splunk SOAR in Phase 2. Building the baseline found one group that spanned the HSMs and the cloud tenant. The HSM and PKI safes now belong to a new Tier 0 Key Custodians group, and the Splunk administrator accounts moved into a vaulted safe under dual control.

The Entra root assigns each group's directory roles, scoped to administrative units where the baseline says so. The management root makes Owner and User Access Administrator eligible only to the Tier 0 group, and gives the read groups standing read roles. Each spoke and the hub make the owning team's Contributor role eligible on that subscription alone.

## Artifacts

| Artifact | Kind |
|---|---|
| [The group baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py) | Real, in this repository |
| [The Entra directory role assignments](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/main.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The management group's role assignments](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/roles.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [Each spoke's eligible roles](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/roles.tf), [the hub's](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/roles.tf), and their tests | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), with the HSM and PKI safes moved to the Tier 0 Key Custodians | Real, in this repository |
| [AMP, Section 5 and the Appendix](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model), version 1.6 | Real, in this repository |
| [Decision CCB-2027-062](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The groups' memberships in Active Directory and Entra ID, and the eligible assignments in the tenant | Notional, would exist in a live system |

## How It Was Verified

- The role check confirms every surface has an administering group, every cloud group's team owns its spokes, no group spans the HSMs and the cloud tenants, and every administering group is activated just in time. It also confirms the baseline matches each spoke's cluster admin group and every group the privileged access policy names. A test proves 21 broken baselines are rejected.
- OpenTofu tests confirm the Tier 0 group alone holds the tenant's six directory roles and is alone eligible for Owner at the management group. No group holds Global Administrator, and each spoke and the hub give exactly one group an eligible role.
