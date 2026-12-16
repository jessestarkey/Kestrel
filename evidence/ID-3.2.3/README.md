# ID-3.2.3: Certificate-Based Credentials

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team (Tier 0 administrators Owen Pritchard and Lena Marsh), with Tomás Herrera (ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(2) (partial) |

## What Was Done

A new certificate profile, service account authentication, issues a one-year client authentication certificate from the online issuing authority. Its AD CS template builds the subject from the account's directory entry, so the certificate carries the account's security identifier. Keyfactor renews it 42 days ahead in the certificate store of the host that runs the service, and an expiry alert fires at 21 days if renewal fails. KMP Section 4's profile table now lists it.

The CyberArk automation account, svc-ansible-pam, now signs in to the PVWA with its certificate instead of an LDAP password. Ansible Automation Platform injects the certificate and key as files for the job only. The gMSA is still preferred where a service supports one, and certificates come next.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certificate profiles](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml), [renewal methods](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/renewal.yaml), and [expiry alerts](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/monitoring.yaml) | Real, in this repository |
| [The cyberark_safes role's certificate sign-in](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/cyberark_safes/tasks/main.yml) | Real, in this repository |
| [The non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), with its service_accounts section | Real, in this repository |
| [KMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan) | Real, in this repository |
| The KESTRELServiceAccount template on the issuing authority, and svc-ansible-pam's certificate in Ansible Automation Platform | Notional, would exist in a live system |

## How It Was Verified

- [The service account check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_accounts.py) fails if a certificate account uses any profile but the service account profile, if that profile authenticates anything but clients or stops renewing on its own, or if the code that signs the account in still passes a password.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_service_accounts.py) proves the check rejects 17 broken copies of the inventory, each for its own reason.
- The PKI checks confirm the new profile fits the KMP, renews within its window, and has an expiry alert, and their tests still reject their broken copies.
- The CyberArk settings test confirms the role signs in through PKI logon and passes no password.
