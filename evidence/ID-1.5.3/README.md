# ID-1.5.3: Hybrid Identity Synchronization Infrastructure Hardening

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

Entra Connect Sync runs on one server at the data center, with a staging server at the alternate site that imports but never exports. Both now sit in the inventory as Tier 0 servers, in the Tier 0 OU and its authentication silo. Defender for Endpoint, file integrity monitoring, and Defender for Identity cover them. Only Domain Admins sit in their local Administrators group, and Windows LAPS rotates the built-in Administrator.

The connector account may only read the directory and write the consistency GUID. It holds no password hash, writeback, or Exchange permission, since KESTREL synchronizes none of those, and its directory permissions are restricted. The role fails if a server runs a version older than the one that supports application authentication to Entra ID, or if its staging mode differs from the register. Entra ID blocks soft matching and hard-match takeover of cloud accounts. That setting needs a Global Administrator, so the Entra root applies it only on a run the break-glass custodians make under a change record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Tier 0 register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tier0.yaml) | Real, in this repository |
| [The Entra Connect hardening role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/entra_connect_hardening/tasks/main.yml) | Real, in this repository |
| [The synchronization feature settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tenant.tf) | Real, in this repository |
| [The data center inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/inventories/datacenter/hosts.yml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), Section 10 | Real, in this repository |
| The role run against both servers, the Global Administrator run, and the connector's application credential | Notional, would exist in a live system |

## How It Was Verified

- [The Tier 0 check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_tier0.py) fails if two servers export, a server sits outside the inventory or the Tier 0 OU, the connector holds a refused permission, or Entra Connect authenticates with a user account. It also fails if soft matching is allowed. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_tier0.py) breaks each rule.
- The Entra root's OpenTofu tests confirm the takeover settings apply only on a Global Administrator run.
- Both run in the Validate infrastructure workflow.
