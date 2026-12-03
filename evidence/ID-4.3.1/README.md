# ID-4.3.1: Privileged Access Management Tool Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.3](https://github.com/jessestarkey/Kestrel/issues/142) |
| Issue | [#143](https://github.com/jessestarkey/Kestrel/issues/143) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-2(6) (partial) |

## What Was Done

KESTREL runs two privileged access tools, one for the cloud and one for everything else. Entra Privileged Identity Management governs cloud roles, the role-assignable administrative groups and the Azure roles at the KESTREL management group. CyberArk Privileged Access Manager, self-hosted on Tier 0 servers in the data center with a standby vault at the alternate site, governs every on-premises and fleet account.

Both tools are configured from one file in the repository, [`privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml). The Entra root and the management root build the PIM policies from it, and the cyberark_safes role builds the vault's safes and members through the PVWA's REST API. CyberArk's components themselves are installed with the vendor's installers under a change record, and the PVWA is named in the Ansible inventory.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The PIM for Groups policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The Azure role PIM policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [The CyberArk safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/cyberark-safes.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The CyberArk vault, PVWA, CPM, and PSM servers, and the tenant's PIM configuration | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The Entra and management group tests confirm every assignment expires, every activation needs a justification and a fresh certificate sign-in, and Tier 0 takes one hour with approval.
