# DI-2.2.3: Pre-Implementation Change Testing and Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-14, on the demo clock |
| Story | [DI-2.2](https://github.com/jessestarkey/Kestrel/issues/204) |
| Issue | [#207](https://github.com/jessestarkey/Kestrel/issues/207) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board |
| Controls supported | CM-3(2) (full), CM-4(1) (partial) |

## What Was Done

Every change now records where it was tested before production: the owning team's stage cluster, the reviewed landing zone plan and its policy gate, the alternate site's standby, or the integration lab. A change tested nowhere records the exception and the extra verification it gets after it lands. The change note job refuses a merge with no test environment, no result, or an untested change missing its exception.

## Artifacts

| Artifact | Kind |
|---|---|
| [The change record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/change.yaml) | Real, in this repository |
| [The change note script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/change_note.py) | Real, in this repository |
| [CMP version 0.20](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#2-change-management), Section 2 | Real, in this repository |
| Test evidence on each change record | Notional, would exist in a live system |

## How It Was Verified

- The change record check fails if a test environment drops out of the template, or if an untested change stops requiring its exception and extra verification.
- Its test fails an untested change with no exception, and passes one that has it.
- [The change record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check_change.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check_change.py) run in the Validate infrastructure workflow.
