# AP-5.1.2: Risk Trend Reporting and Escalation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AP-5.1](https://github.com/jessestarkey/Kestrel/issues/645) |
| Issue | [#647](https://github.com/jessestarkey/Kestrel/issues/647) |
| Performed by | Program Office (PMO ISSE Jordan Ellery) |
| Approved by | Configuration Control Board, [CCB-2027-140](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(4) (partial) |

## What Was Done

The trend report shows how the risk register's design risks moved in a quarter: risks opened, risks closed, and open risks past their review date. It goes into the register's quarterly review, which escalates to the PMO ISSE and the AO any open design risk rated beyond the risk appetite's tolerance for its CCSD rows. The review also escalates one past its review date, within 30 days of its acceptance's expiry, or extended more than once. The triggers are written in the script and the ASP in advance.

Run on the current register, it escalates RISK-2028-007, which is rated Moderate on mission data and whose acceptance expires 2028-09-30. The first quarterly report is 2029-Q1, due 2029-03-31, as a recurring cycle.

**Amended 2028-09-29.** The report first read a separate architecture risk register and wrote a feed into the program risk register. Under CCB-2027-142 it reads the design risks in the risk register directly, so the feed is gone and escalation runs through the register's own review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The trend report](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/architecture_trend.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_architecture_trend.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, architecture risk movement | Real, in this repository |
| Each quarter's report to the risk register's review | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The trend test passes 11 cases built from the demo clock, among them each escalation trigger and a risk opened and one closed in the quarter. Another confirms that only entries with an architecture block count.
