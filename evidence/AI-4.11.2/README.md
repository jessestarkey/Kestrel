# AI-4.11.2: Abuse Case Test Execution and Findings Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(2) (partial) |

## What Was Done

The ML Team runs the whole set against ML Dev/Test twice a year, with the Security Team, and again whenever the control a case tests changes. Each execution records who ran it, each case's result, and the finding opened for each failure.

The check refuses an execution that skips a case or names no finding for a failure, and fails once the set has gone more than six months without a run.

Items to confirm on a live system:
- The first execution, owned by the ML Team with the Security Team, once the training pipeline runs in ML Dev/Test.

## Artifacts

| Artifact | Kind |
|---|---|
| [The abuse case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/abuse-cases.yaml) | Real, in this repository |
| Execution records and findings | Notional, would exist in a live system |

## How It Was Verified

- [The abuse case test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_abuse_cases.py) rejects an execution after the clock, one naming no one, one missing a case, a failure with no finding, and a set last run over six months ago.
