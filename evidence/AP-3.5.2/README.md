# AP-3.5.2: Findings Remediation Tracking and Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with each owning team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-8 (full) |

## What Was Done

No test has run, so the findings register is empty, and the tracking process is built for the first report. Each finding will be placed in a VPMP tier from four inputs the tester rates, with the same decision model every scanner finding uses.

A script gives each open finding to the enterprise remediation ranking as a vulnerability. A finding rated Moderate or above enters the risk register, and one that misses its deadline becomes a POA&M item. A fix is validated by repeating the technique, and the record says whether it removed the instance or the pattern.

## Artifacts

| Artifact | Kind |
|---|---|
| [The penetration testing record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/test_check.py) | Real, in this repository |
| [The ranking input](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/rank.py) | Real, in this repository |
| [ASP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#7-penetration-testing) | Real, in this repository |

## How It Was Verified

- The check fails when a finding's tier or deadline differs from the VPMP model, or the ranking cannot place it.
- It fails when a Moderate finding names no risk register entry, or an overdue finding names no POA&M item sourced from it.
