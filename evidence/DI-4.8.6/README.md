# DI-4.8.6: Patch Compliance Tracking and Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#269](https://github.com/jessestarkey/Kestrel/issues/269) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-2(2) (partial) |

## What Was Done

A compliance report now measures every finding against its VPMP deadline. It reads two exports, the VULN project's tickets and ACAS's open findings, since ACAS's credentialed scans decide whether an update is installed. It sorts each ticket by asset class as on time, late, open, or past due.

A past-due finding names the deadline exception that covers it, or is flagged as uncovered for the ISSM. The report also lists every security directive with its status. An ACAS finding with no open ticket for the same host and flaw is untracked, which means intake from scan to ticket has failed, so the report exits with an error.

The new VPMP Section 7 sets how the report is used: daily, by the Security Team, with its counts in each continuous monitoring cycle. Notional exports with one finding in each state let a test prove the sorting on a fixed date.

## Artifacts

| Artifact | Kind |
|---|---|
| [The compliance report](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/compliance.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/test_compliance.py) and [sample exports](https://github.com/jessestarkey/Kestrel/tree/main/infra/vpmp/fixtures) | Real, in this repository |
| [VPMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#7-patch-compliance-tracking-and-reporting) | Real, in this repository |
| The daily reports and the ACAS and Jira exports | Notional, would exist in a live system |

## How It Was Verified

The test runs the report on 2028-04-05 against the sample exports and confirms each of eight results, including that an untracked scan finding fails the run.
