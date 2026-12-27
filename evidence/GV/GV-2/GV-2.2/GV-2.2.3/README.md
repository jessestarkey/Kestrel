# GV-2.2.3: Exception Trend Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [GV-2.2](https://github.com/jessestarkey/Kestrel/issues/1380) |
| Issue | [#1383](https://github.com/jessestarkey/Kestrel/issues/1383) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The exception register tracked each exception to its end date, but nothing showed where exceptions cluster. A quarterly trend report now groups the population by requirement, control family, and owner, with age bands and renewal counts. It groups by requirement rather than requester, since repeated exceptions to one control point to a problem with the control. Three or more exceptions to one requirement are flagged as a design signal.

The report goes to the steering committee each quarter from 2029-06-30, and it feeds the leadership posture dashboard. Each report is filed in the exception register, and a check fails a missing or late report, or one whose counts do not match the register. The Policy Exception Register page shows the same grouping, regenerated with the page.

## Artifacts

| Artifact | Kind |
|---|---|
| [The trend report and check](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/trends.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/test_trends.py) | Real, in this repository |
| [The exception register](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml), with its trend reporting terms | Real, in this repository |
| [The Policy Exception Register](https://github.com/jessestarkey/Kestrel/wiki/Policy-Exception-Register), Trends section | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 5 | Real, in this repository |
| Each quarterly report to the steering committee, from 2029-06-30 | Notional, scheduled through the recurring cycles |

## How It Was Verified

The check passes with no report yet due. Its test confirms the grouping and the design signal, and it rejects seven broken records. Among them are a missing first report, a gap longer than the cadence, a report dated after the clock, and a report with counts that do not match.
