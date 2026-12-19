# DI-5.2.2: Ransomware-Protected Folders

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

Controlled folder access now blocks untrusted processes from changing protected folders on every Windows server and privileged access workstation. The defender_endpoint role sets it to block after onboarding, and tamper protection keeps a local administrator from turning it off. Windows protects the user profile folders by default, and KESTREL adds the folders whose loss would cost the program most: the Veeam backup server's configuration backups and the CyberArk vaults' safes. Each folder's own service is listed as an allowed application.

Microsoft offers controlled folder access on Windows only, and only with Defender Antivirus in active mode, which every Windows host runs. On RHEL, the host protection register records what covers the gap: immutable backups under the backup baseline, AIDE on the Tier 0 hosts, and fapolicyd from Phase 3. Splunk raises a high finding on every block or audit event, 1123 or 1124, since ransomware touches protected folders first.

Items to confirm on a live system:
- The Veeam and CyberArk folder and service paths on the installed releases.
- That a test write by an untrusted process to a protected folder is blocked and reaches Splunk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_host_protection.py), with its test | Real, in this repository |
| [The defender_endpoint role's protection settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml), [their tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/protection_windows.yml), [the daily read-back](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/files/verify-protection.ps1), and [the settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/host-protection-settings.yml) | Real, in this repository |
| [The controlled folder access detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| [CMP, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#7-endpoint-security-controls) | Real, in this repository |
| The first verification run with controlled folder access on every Windows host | Notional, would exist in a live system |

## How It Was Verified

- The host protection check fails if controlled folder access only audits, or if protected folders name a group the inventory does not have. It also fails if the RHEL gap gives no reason or cover.
- Its test proves each of those, and the settings playbook test confirms the block value.
