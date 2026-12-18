# RC-1.1.3: Backup Coverage Strategy Periodic Review and Update

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

The coverage baseline now carries its own review record: a version, the date of its last review, its next due date, and the changes that force an early review. Those changes are a system reaching production, a system changing its recovery objective, a system changing its mechanism, and a strategy gap closing. The first review reissued the baseline as version 2.0.

A review cannot be skipped by editing the baseline quietly. The record holds a fingerprint of every system's name, objective, mechanism, and workstream, and the check fails when the baseline no longer matches it. The engineer who makes the change then reviews it, refreshes the fingerprint, and raises the version.

Each review reissues the baseline to the three places that build against it. The backup policies, the jobs, and the native exports each name the baseline version they follow, and the check fails if any lags behind. Contingency Plan Section 1 states the current version. The next annual review is due 2029-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml), with its review record | Real, in this repository |
| [The policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/policies.yaml), [the jobs](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml), and [the exports](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/exports.yaml), each naming the baseline version | Real, in this repository |
| [The strategy check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_strategy.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_strategy.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 1 | Real, in this repository |

## How It Was Verified

- The strategy check fails when a system's objective, mechanism, or workstream changes without a refreshed fingerprint.
- It fails when the review is overdue against the demo clock, or when a policy, job, or export file names an older version.
- It fails when Contingency Plan Section 1 states a different version.
