# DI-2.2.1: Change Approval Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-14, on the demo clock |
| Story | [DI-2.2](https://github.com/jessestarkey/Kestrel/issues/204) |
| Issue | [#205](https://github.com/jessestarkey/Kestrel/issues/205) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3 (partial) |

## What Was Done

Every change now has a defined record and approval path. A change made as code is approved on its merge request by a second reviewer from the owning team, under the protected branch rules DI-2.1.2 set. Any other change is a Change request in Jira Service Management, and a standard change cannot be implemented until it is approved.

The change record definition sets the record's fields and workflow for both paths, and lists word for word the changes that go to the Configuration Control Board. A change note job on every merge request refuses the merge until the record is complete.

## Artifacts

| Artifact | Kind |
|---|---|
| [The change record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/change.yaml) | Real, in this repository |
| [The merge request template](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge_request_templates/Default.md) | Real, in this repository |
| [The change note job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sia-intake.gitlab-ci.yml) and [its script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/change_note.py) | Real, in this repository |
| [CMP version 0.20](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#2-change-management), Section 2 | Real, in this repository |
| The Change request type and its workflow in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The change record check fails if a standard change can be implemented before approval, or if the board's list stops matching CMP Section 2.
- Its test edits each rule and expects the check to fail, and feeds the change note check complete and incomplete descriptions.
- [The change record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check_change.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check_change.py) run in the Validate infrastructure workflow.
