# AI-4.2.2: Periodic Training Infrastructure Access Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.2](https://github.com/jessestarkey/Kestrel/issues/755) |
| Issue | [#757](https://github.com/jessestarkey/Kestrel/issues/757) |
| Performed by | ML Team, with the ISSO |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-5(5) (partial) |

## What Was Done

AMP Section 6 now holds a training platform campaign, run twice a year inside the Identity focus area's access reviews. It covers every group and identity in the training register's access list, the custom roles' holders, and the model registry's write permission.

Service accounts are reviewed as closely as people, since a retired pipeline's identity keeps its grants. Each reviewer sees the last 180 days of workspace sign-ins and activity beside each grant, and a grant nobody used is revoked.

The campaign's findings stay in the register with an owner and a due date, and the training check fails once one is past due on the demo clock. The first campaign is scheduled as a recurring cycle.

Items to confirm on a live system:
- Entra ID Governance can present the workspace's sign-in and activity records beside each grant, owned by the ML Team, at the first campaign.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP Section 6](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#6-access-review) | Real, in this repository |
| The review settings in [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| Campaign records | Notional, would exist in a live system |

## How It Was Verified

- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) confirm the review runs twice a year, and reject a yearly cadence.
- The policy framework check passes with the amended AMP.
