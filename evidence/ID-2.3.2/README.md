# ID-2.3.2: SSO Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-2.3](https://github.com/jessestarkey/Kestrel/issues/70) |
| Issue | [#72](https://github.com/jessestarkey/Kestrel/issues/72) |
| Performed by | Platform Team, with Tier 0 administrators Owen Pritchard and Lena Marsh for the AD FS farm |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | IA-2(10) (full, with SSO Planning) |

## What Was Done

The Entra root builds an application registration and enterprise application for each Entra entry in the register: Pomerium, GitLab, Jira, Confluence, Artifactory, and Dependency-Track. Each requires assignment, so only the groups behind the entry's entitlement bundles receive a token. Pomerium carries the one sign-on to every mission application behind the identity-aware proxy.

The `adfs_federation` Ansible role builds the AD FS farm on two data center nodes and one at the alternate site. It then builds a relying party trust for each SAML entry, namely Splunk, the CyberArk PVWA, and Panorama. For each OIDC entry, Ansible Automation Platform and Keyfactor Command, it builds an application group. Each federation admits only the groups its entry names, resolved to their SIDs.

Microsoft's admin portals ask for a new sign-in every hour, and the data center administrative consoles ask at every visit. Neither shares the user session.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Entra single sign-on configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/sso.tf) | Real, in this repository |
| [The AD FS role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/adfs_federation) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-adfs.yml) | Real, in this repository |
| [The AD FS farm in the inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/inventories/datacenter/hosts.yml) | Real, in this repository |
| The applied tenant configuration, the running farm, and each product's federation settings | Notional, would exist in a live system |

## How It Was Verified

- [The single sign-on test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/sso.tftest.hcl) proves that each application trusts only KESTREL's tenant and requires assignment, and that only assigned bundles receive tokens. It also proves the admin portals ask again every hour and a bundle with no groups is refused.
- [The AD FS settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/adfs-federation-settings.yml) proves each AD FS application names its groups and exact endpoints, and that the farm has a node at the alternate site.
- The AD FS nodes are in the Tier 0 Windows endpoint class, so the endpoint and file integrity checks cover them.
