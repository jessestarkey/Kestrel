# DI-2.2.2: Change Risk Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-14, on the demo clock |
| Story | [DI-2.2](https://github.com/jessestarkey/Kestrel/issues/204) |
| Issue | [#206](https://github.com/jessestarkey/Kestrel/issues/206) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-4 (partial) |

## What Was Done

Every change now carries a security impact note that answers CMP Section 2's four questions before the change is approved. The merge request template asks them as headings, and the change note job refuses a merge with any question unanswered. A Change request asks the same four questions.

The note feeds the Security Impact Analysis intake (GV-5.11.1), which already runs on the same merge request. A change the note rates High goes to the Configuration Control Board.

## Artifacts

| Artifact | Kind |
|---|---|
| [The change record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/change.yaml) | Real, in this repository |
| [The merge request template](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge_request_templates/Default.md) | Real, in this repository |
| [The change note script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/change_note.py) | Real, in this repository |
| [CMP version 0.20](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#2-change-management), Section 2 | Real, in this repository |
| Each merge request's change-note.json | Notional, would exist in a live system |

## How It Was Verified

- The change record check fails if the questions differ from CMP Section 2, or if the template stops asking any of them in order.
- Its test fails a description with an unanswered question, and the untouched template.
- [The change record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check_change.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check_change.py) run in the Validate infrastructure workflow.
