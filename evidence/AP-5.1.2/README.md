# AP-5.1.2: Risk Trend Reporting and Escalation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE Jordan Ellery) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(4) (partial) |

## What Was Done

The trend report shows the register's movement in a quarter: entries opened, entries closed, and open entries past their review date. It escalates to the PMO ISSE and the AO any open entry rated beyond the risk appetite's tolerance for its CCSD rows, past its review date, within 30 days of its acceptance's expiry, or extended more than once. The triggers are written in the script and the ASP in advance.

Run on the current register, it escalates ARK-2028-003, which is rated Moderate on mission data and whose acceptance expires 2028-09-30. The first quarterly report is 2028-Q4, due 2029-02-15, as a recurring cycle.

## Artifacts

| Artifact | Kind |
|---|---|
| [The trend report](https://github.com/jessestarkey/Kestrel/blob/main/tools/architecture-risks/trend.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/architecture-risks/test_trend.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, architecture risk movement | Real, in this repository |
| Each quarter's report to the risk steering review | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The trend test passes 11 cases built from the demo clock, among them each escalation trigger, an entry opened and one closed in the quarter, and the feed to the program register.
