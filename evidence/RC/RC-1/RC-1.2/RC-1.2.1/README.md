# RC-1.2.1: Automated Backup Job Deployment and Scheduling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-30, on the demo clock |
| Story | [RC-1.2](https://github.com/jessestarkey/Kestrel/issues/1290) |
| Issue | [#1291](https://github.com/jessestarkey/Kestrel/issues/1291) |
| Performed by | Platform Team, with Tier 0 administrators for the Veeam server |
| Approved by | Configuration Control Board |
| Controls supported | CP-9 (partial) |

## What Was Done

Every backup job for a system at the `4h` objective that is built as code is now defined in `infra/backup/jobs.yaml`. Ansible builds the Veeam jobs from that file on the Veeam server, which sits in the Tier 0 segment because it holds every domain controller's image. Five jobs protect the directory, the PKI hosts, the CyberArk vault, Panorama's configuration exports, and the DNS appliances' Grid backups. The PKI job excludes the nShield key files, which go only to the standby HSM. A copy job sends each restore point to the alternate site's hardened repository over F19 and to the immutable backup store in US Gov Arizona over F20.

The documentation platform's shared home was the open coverage gap, since Azure Backup supports NFS shares only in preview. A job in the confluence namespace now syncs the share, mounted read-only, into the Arizona store every 15 minutes over the new flow F49. It signs in with its own workload identity, which may write new versions into its one container but never delete one. The container locks every version for a year. The gap is closed, and the coverage baseline lists the shared home as in place.

The Arizona store is a storage account with version-level immutability, no shared keys, no public access, and a private endpoint in the recovery network. Its key comes from Platform Prod's recovery vault, also in Arizona, so a recovery does not wait on Virginia. A Tier 0 administrator applies its OpenTofu root, since it sets a custom role and a locked retention.

Three `4h` systems stay planned: the source code platform, the service desk platform, and the artifact repository. Their backups are written when those platforms are built as code. Cloud virtual machines join with the Azure Backup vaults in Phase 2, since no cloud machine sits at the `4h` objective.

Items to confirm on a live system:
- The Veeam cmdlet parameters, against the PowerShell reference for the installed release.
- That Veeam signs in to the Arizona store with Entra ID, since shared keys are off.
- That azcopy's WORKLOAD sign-in uses the Azure Government endpoint the job sets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The job definitions](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) | Real, in this repository |
| [The Veeam role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/veeam_jobs) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-veeam.yml) | Real, in this repository |
| [The shared home's backup job](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/confluence/backup.yaml) | Real, in this repository |
| [The immutable backup store](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/backup) and its tests | Real, in this repository |
| [The coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check.py), and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check.py) | Real, in this repository |
| [The Contingency Plan, draft 0.6](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| The first run of each Veeam job, and its restore point in each repository | Notional |
