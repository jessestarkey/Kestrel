# RK-1.4.3: Risk Acceptance Periodic Re-Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [RK-1.4](https://github.com/jessestarkey/Kestrel/issues/1518) |
| Issue | [#1521](https://github.com/jessestarkey/Kestrel/issues/1521) |
| Performed by | ISSM Marcus Oyelaran, with the PMO ISSE and the AO as deciders |
| Approved by | Configuration Control Board, [CCB-2027-099](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The ISSM re-reviews every granted acceptance each quarter, and again before each expiration. The SADD's activity metadata gives a semi-annual cadence, but its design intent, the SIP's re-rating, and the charter all re-review each quarter, so the process follows the quarter. A re-review is a new decision against the bands then in force, made by the authority the ladder entitles today. It continues the acceptance, closes it, or extends it for up to a year. A condition that has become fixable closes the acceptance and opens a POA&M item the same day.

An acceptance extended repeatedly is a finding about the program rather than about the risk. The second and later extensions therefore go to the AO, whatever the rating, and the register shows each acceptance's extension count. The charter's yearly appetite review reads that count.

The first quarterly cycle is scheduled as a recurring issue. It is due within a quarter of the first three decisions, and it reviews ACC-2028-003 before that acceptance expires on 2028-06-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Risk Acceptance Process](https://github.com/jessestarkey/Kestrel/wiki/Risk-Acceptance-Process), Section 3 | Real, in this repository |
| [The acceptance check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_acceptances.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_acceptances.py) | Real, in this repository |
| The first quarterly cycle issue | Real, on the board |
| Each quarter's review record | Notional, would exist in a live system |

## How It Was Verified

- The check fails any granted acceptance not decided or re-reviewed within the last quarter, a review by someone not entitled to decide it, and a second extension not made by the AO. Its test proves each.
- The demo clock's pace check fails once a cycle passes its due date without a record, so a missed re-review stops the Validate infrastructure workflow.
