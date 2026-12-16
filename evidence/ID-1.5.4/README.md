# ID-1.5.4: Tier 0 and Local Administrator Credential Rotation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | IA-5 (partial) |

## What Was Done

A playbook resets the krbtgt key twice every 180 days. It checks replication before each reset, and it refuses the second until every domain controller holds the first and ten hours have passed. Ten hours is the longest a ticket lives, so no ticket signed with the old key survives the second reset.

Windows LAPS now runs on every Windows host but the domain controllers. Each built-in Administrator gets a 20-character password, changed every 30 days and within eight hours of any use. It is encrypted in Active Directory, so only that tier's administrators can read it. The domain controllers' restore mode passwords stay sealed with the break-glass set. The Entra Connect connector account cannot be a group Managed Service Account, so it sits in a new dual-control CyberArk safe and rotates every 90 days, alongside the Keyfactor service account.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Tier 0 register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tier0.yaml) | Real, in this repository |
| [The krbtgt rotation playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/rotate-krbtgt.yml) | Real, in this repository |
| [The Windows LAPS role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/windows_laps/tasks/main.yml) | Real, in this repository |
| [The KESTREL-Directory safe](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-and-secret-rotation), Section 3 | Real, in this repository |
| The first two krbtgt resets, the LAPS passwords, and the vaulted connector password | Notional, would exist in a live system |

## How It Was Verified

- [The Tier 0 check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_tier0.py) fails if krbtgt is reset once, less than ten hours apart, or less often than every 180 days. It also fails if LAPS stores a password in clear or for more than 30 days, or a vaulted account sits outside an existing safe. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_tier0.py) breaks each rule.
- The CyberArk safe test confirms the new safe is under dual control.
- Both run in the Validate infrastructure workflow.
