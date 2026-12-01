# GV-1.5.3: Board Decision and Escalation Log

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-05, on the demo clock |
| Story | [GV-1.5](https://github.com/jessestarkey/Kestrel/issues/1365) |
| Issue | [#1368](https://github.com/jessestarkey/Kestrel/issues/1368) |
| Performed by | Chief engineer, with the PMO ISSE |
| Approved by | Chief engineer |
| Controls supported | CM-3 (partial) |

## What Was Done

The decision log records each decision’s meeting, item, source, disposition, and rationale, with its conditions tracked to closure. It has 13 decisions so far, with one condition open, and is kept apart from the individual change records each process keeps.

The log is reviewed each month. The first cycle is its own board issue, [#1630](https://github.com/jessestarkey/Kestrel/issues/1630), due 2027-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Configuration Control Board decision log](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |
| [The decision log check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccb/check.py) and [its test of broken logs](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccb/test_check.py) | Real, in this repository |
| The first monthly cycle, [#1630](https://github.com/jessestarkey/Kestrel/issues/1630), created by [`tools/github/recurring.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |

## How It Was Verified

- The log check confirms the decisions run in sequence with dates that never go backward, and every source names real SABER work. It also confirms every condition is open or closed, and every decision cited anywhere in the repository exists. Its test rejects six broken logs. They run in the Validate infrastructure workflow.
