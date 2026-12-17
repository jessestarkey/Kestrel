# ID-1.1.5: Provisioning-on-Enrollment Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(1) (partial) |

## What Was Done

A new person's account is created by automation, not by hand. The daily personnel sync stages it from the person's record, disabled, anchored, marked, and holding no group, in their team's Users OU. When the team lead approves the Account Enrollment request, one Ansible Automation Platform workflow binds the card and then runs the enrollment playbook.

The playbook enables the account only if exactly one staged account carries the DoD ID number, its card is bound, and it still holds no group. The person may then sign in and reach the training and rules of behavior pages. Every role comes later through an entitlement bundle, so enrollment never grants access beyond the baseline.

## Artifacts

| Artifact | Kind |
|---|---|
| [The personnel sync playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml) | Real, in this repository |
| [The enrollment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-person.yml) | Real, in this repository |
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [AMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |

## How It Was Verified

- The enrollment check fails if an account is staged enabled or with a group, the enrollment playbook does not enable it, or the sync playbook ever does.
- [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/personnel-sync.yml) confirms the staged account is disabled, needs a smart card, and carries its anchor and every mark, and that enabling requires a bound card and no group.
