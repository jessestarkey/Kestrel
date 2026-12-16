# ID-3.2.4: Client Secret Fallback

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

Five directory service accounts still need a password, because their services accept nothing stronger. Each one's inventory entry records why neither a gMSA nor a certificate works. Keyfactor Command's services run under a domain account, Veeam's PowerShell sign-in takes a password, and the Infoblox API takes basic authentication. The firewalls and the fabric bind to the directory with a password.

Each password sits in a CyberArk safe of the account's own tier, which the CPM manages. Two new safes hold them, KESTREL-ServiceAccountsT0 and KESTREL-ServiceAccounts, and the Veeam account stays in the dual-control backup safe. Their users maintain the accounts and never retrieve a password. The directory bind passwords change in the same change as the apply that pushes them to the devices, so a device never holds a stale one.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), with its service_accounts section, with each secret account's reason | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), with the two service account safes | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |
| The five passwords, onboarded to the CPM in their safes | Notional, would exist in a live system |

## How It Was Verified

- [The service account check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_accounts.py) fails if a secret account gives no reason, if its safe is not CPM-managed or belongs to another tier, or if a directory bind password rotates apart from the apply that pushes it.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_service_accounts.py) proves the check rejects 17 broken copies of the inventory, each for its own reason.
- The privileged access check and the CyberArk settings test still pass with the two new safes.
