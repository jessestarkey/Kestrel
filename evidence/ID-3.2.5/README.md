# ID-3.2.5: Service Account Code Authentication Integration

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

Each directory service account's inventory entry now names the code that obtains its credential at run time. A gMSA's password is read by Windows from the domain controllers, so no code holds it. The CyberArk automation reads its certificate from files Ansible Automation Platform injects for the job. Windows services receive a changed password through a CPM usage, and automation retrieves one through the Central Credential Provider for each run.

The firewalls' and the fabric's bind passwords reach OpenTofu only as sensitive variables with no default, filled from CyberArk by the pipeline. No Ansible inventory or role default holds a literal password.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), with its service_accounts section, with each account's consumer | Real, in this repository |
| [The cyberark_safes role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/cyberark_safes/tasks/main.yml) and the [Panorama](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/variables.tf) and [ACI](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/variables.tf) variables | Real, in this repository |
| Ansible Automation Platform's Central Credential Provider lookups and the CPM usages for the Keyfactor services | Notional, would exist in a live system |

## How It Was Verified

- [The service account check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_accounts.py) fails if a consumer file does not exist or does not name its account, if an OpenTofu variable carrying a password is not sensitive or has a default, or if any inventory or role default writes in a password.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_service_accounts.py) proves the check rejects 17 broken copies of the inventory, each for its own reason.
