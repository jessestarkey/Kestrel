# ID-1.7.3: Permissions Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [ID-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Platform Team |
| Approved by | The ISSM, for the AMP's Section 5, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(6), AC-6 (partial) |

## What Was Done

Granted access that goes unused is now taken back. Defender for Cloud's entitlement management is not available in Azure Government, and Microsoft Entra Permissions Management was retired in 2025, so KESTREL runs its own analysis. `right_size.py` reads each bundle membership's last sign-in and each Azure role assignment's last action, exported daily from Splunk. A grant unused for 90 days, or never used 120 days after it was granted, is proposed for removal to the bundle's approver.

The approver decides within 14 days. IT Operations removes the grant when the approver says so, or when no decision arrives. A kept grant is not proposed again for 90 days. Break-glass accounts are never proposed, and privileged roles are held just in time, so they never appear. The terms are in the entitlement catalog's new `permissions_management` block, and the AMP's Section 5 states them.

## Artifacts

| Artifact | Kind |
|---|---|
| [`entitlements.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml), the `permissions_management` block | Real, in this repository |
| [`right_size.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/right_size.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_right_size.py) | Real, in this repository |
| [The entitlement check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_entitlements.py), rule (9), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_entitlements.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Section 5, Permissions management | Real, in this repository |
| The daily Splunk exports of last use, and the approvers' decisions | Notional |

## How It Was Verified

- The test runs the analysis on invented exports at a fixed date. It proposes the stale and never-used grants, removes the undecided and the decided, and leaves a used grant, a new grant, a kept grant, and a break-glass account alone.
- The entitlement check passes, and its test rejects 18 broken catalogs, among them a year-long unused period and a kept undecided proposal.
- Azure Government's lack of CIEM was read from Microsoft's Defender for Cloud cloud support matrix.
