# GV-5.10.3: Periodic Authorization Status Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [GV-5.10](https://github.com/jessestarkey/Kestrel/issues/1488) |
| Issue | [#1491](https://github.com/jessestarkey/Kestrel/issues/1491) |
| Performed by | Security Team (ISSM, Marcus Oyelaran) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6 (partial) |

## What Was Done

The Continuous Monitoring Plan made its quarterly report to the AO the authorization status report too, but nothing said what that report covers. Two Security Impact Analysis records wait on "the first quarterly report after the interim authorization to test", which falls due 2028-03-31. The Ongoing Authorization page now sets the report's content, cadence, and delivery. Each report covers five things:
1. The authorization's standing and the time left
2. Each condition, with its POA&M item and whether that item still finishes in time
3. Each change assessed since the last report, from the SIA records still marked Pending
4. The dated triggers within the next year
5. The controls whose status moved, from the evidence records filed in the quarter

A script drafts each report from those records, so no figure is typed by hand, and the ISSM adds the determination. Its test drafts the 2028-Q1 report and confirms it names all five conditions and both pending SIA records. After sending, the ISSM marks each reported SIA record with the cycle, so none is reported twice.

The first cycle, 2028-Q1, is due 2028-03-31. Each cycle's report is filed as its record under this activity.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Ongoing Authorization page](https://github.com/jessestarkey/Kestrel/wiki/Ongoing-Authorization), Section 2 | Real, in this repository |
| [The report draft script](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/status_report.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_status_report.py) | Real, in this repository |
| Each report as sent to the AO through eMASS | Notional |
