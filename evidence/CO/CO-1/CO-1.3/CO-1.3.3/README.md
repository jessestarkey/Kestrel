# CO-1.3.3: Evidence Completeness/Quality Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [CO-1.3](https://github.com/jessestarkey/Kestrel/issues/1574) |
| Issue | [#1577](https://github.com/jessestarkey/Kestrel/issues/1577) |
| Performed by | Security Team (ISSOs, with the ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The evidence repository held every record, but nothing checked whether the set was complete for the controls a cycle covers, or whether a record shows what it claims. A completeness report now reads the assessment calendar and the evidence records. For any cycle, it lists the controls with no record apart from the controls whose newest record has passed its window, since the first is a collection gap and the second a cadence problem.

Automation cannot tell whether a record demonstrates the setting it is tagged with, so the check stays human. At least 30 days before each cycle opens, an ISSO runs the report and samples at least five of the cycle's records by hand. A record that does not show its control becomes a follow-up task for the activity that filed it. Each review is filed in the quality record, and a check fails a cycle whose review is late, made by someone other than an ISSO, or short of samples.

On the 2028-12-31 clock, the report for the ATO assessment cycle shows 355 controls current, none stale, and 13 with no record yet. The first reviews fall due 2029-06-01, ahead of the cycles opening on 2029-07-01. The ATO assessment cycle itself is the SCA's, and it opened before this activity existed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The completeness report and check](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/completeness.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/test_completeness.py) | Real, in this repository |
| [The quality review record](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/quality.yaml) | Real, in this repository |
| [The Continuous Monitoring Plan](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan), Section 4 | Real, in this repository |
| Each cycle review and its sampled records, filed from 2029-06-01 | Notional, scheduled through the recurring cycles |

## How It Was Verified

The check passes on the committed record and names the next review due. Its test builds a cycle and its records from the demo clock and confirms the report separates missing, stale, and current controls. It also rejects ten broken reviews, among them a reviewer who is not an ISSO, too few samples, and a record that does not show its control with no follow-up. It also rejects a missing count, and a cycle whose review window opened with no review.
