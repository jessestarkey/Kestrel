# ID-1.5.1: Directory Service Configuration Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | CM-6 (partial) |

## What Was Done

The domain controllers carry identity-role settings on top of the Windows Server STIG, held in the Tier 0 register. They require LDAP signing and channel binding, and they log every client that still binds without signing. They refuse LM and NTLMv1, accept only AES Kerberos encryption, and require a strong certificate mapping for every smart card logon. The print spooler is disabled on each of them.

The hardening role removes unconstrained delegation from every account except the domain controllers. It fails if any account holds constrained or resource-based delegation the register does not list, and the register lists none. Ordinary users can no longer join computers to the domain, and every Tier 0 account is marked sensitive so it cannot be delegated. The role also fails if AdminSDHolder grants access to any principal beyond the built-in ones, and if any trust lacks SID filtering. The forest has no trusts today.

Splunk alerts when delegation is granted to an account or AdminSDHolder changes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Tier 0 register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tier0.yaml) | Real, in this repository |
| [The directory hardening role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/directory_hardening/tasks/main.yml) | Real, in this repository |
| [The Tier 0 hardening playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-directory.yml) | Real, in this repository |
| [The Tier 0 detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-tier0.yaml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), Section 10 | Real, in this repository |
| The role run against the domain controllers, and the event 2889 history it leaves | Notional, would exist in a live system |

## How It Was Verified

- [The Tier 0 check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_tier0.py) fails if the directory accepts unsigned LDAP, a weak certificate mapping, or RC4. It also fails if the spooler runs, any account but a domain controller holds unconstrained delegation, or delegation lacks an approved SIA. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_tier0.py) breaks each rule.
- The Ansible test `directory-hardening-settings.yml` confirms the role's values match the register.
- Both run in the Validate infrastructure workflow.
