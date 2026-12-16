# ID-3.2.1: Service Account Creation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team (Tier 0 administrators Owen Pritchard and Lena Marsh), with Tomás Herrera (ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-9 (partial) |

## What Was Done

A service account is now created only through a Service Account Request in the KESTREL Service Desk, which the Platform Team lead and an ISSO both approve. The request names the owner, purpose, scope, sites, and kind. The account then joins the same non-person entity inventory as the cloud workload identities, so recertification reviews both from one list.

The inventory holds seven directory service accounts, each in its owner's Service Accounts OU. These are the AD FS farm's gMSA, the CyberArk and Infoblox automation accounts, the Keyfactor and Veeam service accounts, and the bind accounts of the firewalls and the fabric. Each existed in the repository already, named in configuration, but none had a request, an owner, or a record. One application account, Dependency-Track's Jira user, is listed with its token in the secrets register.

A new Ansible role builds every account from the inventory. It makes the forest's Key Distribution Service root key once, builds each gMSA with only its named hosts allowed to read the password, and creates the other accounts with a random password the CPM replaces at onboarding. Every non-gMSA account joins a group the Windows baseline denies interactive, remote desktop, and batch sign-in.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), with its service_accounts section | Real, in this repository |
| [The service_accounts Ansible role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/service_accounts), with [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/service-accounts.yml) and [settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/service-accounts-settings.yml) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |
| The Service Account Requests KSD-2311 to KSD-2317, with their approvals | Notional, would exist in a live system |

## How It Was Verified

- [The service account check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_accounts.py) fails if any file under infra names a service account the inventory does not hold, if an account lacks its request, owner OU, tier, or purpose, or if an account sits outside the data center and the alternate site.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_service_accounts.py) proves the check rejects 17 broken copies of the inventory, each for its own reason.
- The Ansible settings test confirms each owner has a directory OU, each gMSA's retrievers group is built from an inventory host group with hosts, and the AD FS farm runs under the registered gMSA.
- The KDS root key and New-ADServiceAccount parameters were checked against Microsoft's gMSA getting started guide and its KDS root key page.
