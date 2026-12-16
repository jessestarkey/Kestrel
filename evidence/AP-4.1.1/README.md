# AP-4.1.1: Branch Protection Rule Enforcement Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-4.1](https://github.com/jessestarkey/Kestrel/issues/620) |
| Issue | [#621](https://github.com/jessestarkey/Kestrel/issues/621) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-5(1) (partial) |

## What Was Done

The branch protection standard names eight rules and what in GitLab each reads. They are no direct push, no force push, no named merger, code owner approval, a second reviewer, no self-approval, a passing pipeline, and signed commits. GitLab enforces the review rules at the group, through a second approval policy in the security policy project. It applies to every protected branch, refuses approval by the author or any committer, and allows no bypass for any user, role, or token. If the policy cannot be evaluated, it fails closed. The group push rule rejects unsigned commits.

A daily scan lists every project in the group from GitLab itself, rather than from a maintained list. It reads each project's protected branches, push rule, and approval settings, and records each rule as met, drifted, or excepted. The report is kept for a year.

Items to confirm on a live system:
- That the approval policy's rule appears in each project's approval rules, as the scan expects.
- The group push rule, set by a group owner.
- That a Maintainer's read_api token can read protected branches, push rules, and approval settings.

## Artifacts

| Artifact | Kind |
|---|---|
| [The branch protection standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml) | Real, in this repository |
| [The approval policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/security-policies/policy.yml) | Real, in this repository |
| [The scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_scan.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_branch_protection_scan.py), in [the governance scans template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/governance-scans.gitlab-ci.yml) | Real, in this repository |
| [The standard's check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_branch_protection.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_branch_protection.py) | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5 | Real, in this repository |
| The first daily report | Notional |

## How It Was Verified

- `python infra/gitlab/check_branch_protection.py` passes: every rule has an evaluator, and the policy, push rule, owners, and Splunk wiring match the standard.
- `python infra/gitlab/test_check_branch_protection.py` rejects 15 broken copies, among them a bypass added to the policy.
- `python infra/pipeline/scripts/test_branch_protection_scan.py` passes 20 cases against a fake GitLab API.
