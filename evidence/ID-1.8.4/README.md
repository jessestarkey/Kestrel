# ID-1.8.4: Duplicate Identity Detection and Reconciliation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the ISSM for privileged accounts |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-4 (partial) |

## What Was Done

The same daily run raises accounts that may belong to one person under three rules. These are two accounts on one DoD ID number in the same tier, a cloud-only Entra ID member shadowing a synchronized account, and an unanchored account matching an anchored one.

The job changes nothing for a candidate. It opens a reconciliation issue, and IT Operations records whether the accounts were merged, the duplicate disabled, or the accounts distinct. The register is empty until the first run, and IT Operations reviews the open candidates each quarter.

## Artifacts

| Artifact | Kind |
|---|---|
| [The account hygiene register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/hygiene.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_hygiene.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_hygiene.py) | Real, in this repository |
| [The decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/account_hygiene.py) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |

## How It Was Verified

- The decider test confirms each rule raises a candidate, and a standard and an administrative account for one person do not.
- The check fails when a rule the register defines is not one the decider raises, a decision is unknown, or a quarter ends with no review.
