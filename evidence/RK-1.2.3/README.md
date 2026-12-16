# RK-1.2.3: Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [RK-1.2](https://github.com/jessestarkey/Kestrel/issues/1508) |
| Issue | [#1511](https://github.com/jessestarkey/Kestrel/issues/1511) |
| Performed by | Program Office (program manager, Dana Whitfield) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-28 (partial) |

## What Was Done

The charter set a yearly review of the appetite statement with the steering committee, but no date and no rule for acceptances granted under a band that later moves. Section 2 now sets both. Each review reads every acceptance granted since the last, by tier and band, since a band routinely exceeded and accepted is a tolerance already revised in practice. When a band moves, an acceptance granted under the old band stands until its own expiry. Its next quarterly re-review then decides it against the new band, and the outcomes that read the ladder are re-run in the same cycle.

The first review is due by 2028-11-18, with Section 1's annual review of the method. The bands are written in the method's ratings and move with them, so reviewing the two together keeps them in step. The check fails once the review date passes without a new one.

The first cycle is proposed for the board's recurring cycles, with RK-1.1.3's window of 2028-10-18 to 2028-11-18.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Risk Management Program Charter, version 0.7](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter), Section 2 | Real, in this repository |
| [The review date in the appetite statement](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/appetite.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_appetite.py) | Real, in this repository |
