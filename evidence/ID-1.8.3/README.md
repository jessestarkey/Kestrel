# ID-1.8.3: Orphaned and Dormant Account Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Tier 0 administrators Owen Pritchard and Lena Marsh for Tier 0 accounts |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(3) (partial) |

## What Was Done

A daily job now disables an account with no sign-in for 35 days and removes one dormant for 90, the thresholds AMP Section 4 states. A Splunk report keeps each account's latest sign-in at a domain controller or in Entra ID, from data Splunk already collects.

The job also disables an account with no owner, meaning a person's account no personnel extract holds, or a service account the non-person entity inventory does not list. Break-glass accounts are excluded, and a Tier 0 account goes to the Tier 0 administrators as a task. A stale sign-in record, or more disables than the personnel sync's guard allows, stops the run instead.

## Artifacts

| Artifact | Kind |
|---|---|
| [The account hygiene register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/hygiene.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_hygiene.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_hygiene.py) | Real, in this repository |
| [The decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/account_hygiene.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_account_hygiene.py) | Real, in this repository |
| [The playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/account-hygiene.yml) | Real, in this repository |
| [The last sign-in report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/identity.yaml) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |

## How It Was Verified

- The decider test confirms dormancy at each threshold, orphan handling, the break-glass exclusion, the Tier 0 task, and both halts.
- The check fails when the thresholds differ from the AMP's, the report reads a source that is not configured, or the guard is looser than the personnel sync's.
