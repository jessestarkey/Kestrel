# GV-5.6.3: Interconnection Agreement Periodic Review and Renewal

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-30, on the demo clock |
| Story | [GV-5.6](https://github.com/jessestarkey/Kestrel/issues/1468) |
| Issue | [#1471](https://github.com/jessestarkey/Kestrel/issues/1471) |
| Performed by | Program Office, with the ISSM |
| Approved by | Configuration Control Board |
| Controls supported | CA-3 (full) |

## What Was Done

Every agreement carries a review date within a year of signing, and the check fails once a review is overdue. An annual review cycle is now on the board, due 2028-12-30, and a change to either side triggers an earlier one.

Each agreement names the firewall rules that carry its flows. The check fails if an expired or terminated agreement is the only cover for a rule that still allows traffic, so ending an agreement means removing its rule.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Interconnection Agreement Register](https://github.com/jessestarkey/Kestrel/wiki/Interconnection-Agreement-Register), generated from [agreements.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/test_check.py) | Real, in this repository |
| [The recurring review cycle](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| [Decision CCB-2027-070](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The check rejects a review set more than a year after signing, and a lapsed agreement whose rule stays open.
- The recurring register lists the 2028 review, so the pace check fails if it passes its due date without a record.
