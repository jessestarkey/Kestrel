# RC-2.1.2: Destructive Backup Operation Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9(7) (full) |

## What Was Done

The backup security register now lists the destructive operations by name, since a retention period cut to a day empties recovery without any logged deletion. There are seven: deleting backups, removing a repository, shortening retention, disabling or deleting a job, removing a lock, changing a Veeam user or role, and weakening an Azure vault. Each names the guard that stops one person from performing it alone.

Veeam's four-eyes authorization is now on. Deleting backups, removing repositories, and changing users, roles, or MFA each wait for a second person's approval, and an unapproved request expires after one day. The approver is a new Security Administrator account held by the Tier 0 key custodians in its own CyberArk safe, outside the backup operators. Four-eyes does not cover retention or job changes, so those keep the Backup Administrator safe's dual control. The compliance-mode copies cannot be unlocked at all.

In Azure, a Resource Guard now sits in its own resource group under a delete lock, and it excludes no critical operation. Every Recovery Services vault must be associated with it, and the check rejects any Backup vault until it is. No standing role is assigned on the guard. The Tier 0 administrators grant its role through PIM for one approved operation at a time.

Splunk raises each destructive request, in Veeam or Azure, to the Security Team at high severity. Contingency Plan Section 4 states the operations and their guards.

Items to confirm on a live system:
- That multi-user authorization with a Resource Guard is available in Azure Government, owned by the Platform Team, by 2029-01-31.
- The Veeam role name the Security Administrator account takes, and the event text four-eyes requests write, owned by the Platform Team, by 2029-01-31.
- A test deletion request that waits for the key custodian's approval and expires unapproved, owned by the Platform Team, by 2029-02-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backup security register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) | Real, in this repository |
| [The security check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_security.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_security.py) | Real, in this repository |
| [The backup store's OpenTofu](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/backup/main.tf), with its Resource Guard and lock, and its test | Real, in this repository |
| [The role catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml) and [the privileged safes](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [The backup health detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/backup-health.yaml) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4, and [the AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan)'s generated role table | Real, in this repository |

## How It Was Verified

- The security check fails if four-eyes is off, if its approvers share the backup operators' safe, or if a destructive operation has no guard.
- It fails if the guard excludes an operation, loses its lock, or leaves a vault unassociated, or if the detection is missing.
- Its test rejects 32 broken copies, and the backup store's OpenTofu test passes seven runs, including the guard and its lock.
- Veeam's documentation confirms which operations four-eyes covers and that requests expire. Microsoft's documentation confirms the Resource Guard's critical operations and its OpenTofu arguments.
