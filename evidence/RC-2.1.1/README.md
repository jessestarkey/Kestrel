# RC-2.1.1: Access Control Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [RC-2.1](https://github.com/jessestarkey/Kestrel/issues/1312) |
| Issue | [#1313](https://github.com/jessestarkey/Kestrel/issues/1313) |
| Performed by | Tier 0 administrators, with ISSO Tomás Herrera |
| Approved by | Configuration Control Board, CCB-2027-093 |
| Controls supported | AC-6(1) (partial) |

## What Was Done

The Veeam backup server holds every domain controller's image, but its safe was Tier 1 and an IT Operations group used it. Both are now Tier 0. Three vaulted accounts carry Veeam's Backup Administrator, Backup Operator, and Restore Operator roles, each bound to its own directory group. The new KESTREL Tier 0 Backup Operators group, Owen Pritchard and Lena Marsh, checks them out through CyberArk.

The Backup Administrator account can delete copies or shorten retention. It sits in the KESTREL-Backup safe with the hardened repositories' root accounts, and every checkout needs an ISSO's approval. The Backup Operator and Restore Operator accounts sit in the new KESTREL-BackupOps safe.

Veeam gives the local Administrators group full rights at installation, and those rights survive while MFA is off. The new veeam_security role binds each role to its group and removes every other holder, including the local and domain administrator groups. The console then requires MFA, runs in FIPS mode, and signs users out after 15 minutes. Ansible uses one MFA-exempt service account, which sits in the dual control safe.

The role catalog adopts Veeam's three roles and records why Security Administrator, Backup Viewer, Tape Operator, and Incident API Operator are not adopted. The AMP's appendix was rebuilt from it.

Only two people hold Tier 0, so the person who administers the domain controllers also administers their backups. Separation is held between accounts and through the ISSOs' approval of each destructive checkout. This is recorded as a residual risk.

Items to confirm on a live system:
- The console's MFA, FIPS mode, and automatic sign-out, which Veeam sets only in its console.
- That Veeam's services run as LocalSystem, and that only the service account is marked MFA-exempt.
- The role cmdlets' parameters on the installed Veeam release, before the role's first run.
- The first quarterly access review's comparison of the console's roles with the register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backup access and encryption register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_security.py), with its test | Real, in this repository |
| [The veeam_security role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/veeam_security) and [the playbook that runs it](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-veeam.yml) | Real, in this repository |
| [The role catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml) and [the CyberArk safes](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [The AMP, version 2.4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Appendix, and [the Contingency Plan, version 0.8](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| The console's role list and MFA setting after the first run | Notional |
