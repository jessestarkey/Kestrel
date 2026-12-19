# GV-3.5.3: SCRM Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-2 (full) |

## What Was Done

The plan is reviewed each year, within a year of its last approval, as a floor. Each review reads the open findings in the Supplier Register and the supply chain risk finding register, the latest dependency map refresh, and every trigger event since the last review. The supply chain lead decides each trigger event within 30 days, as a revision or as no change with the reason.

The record holds four trigger events. Three are ownership changes the supplier register records: Palo Alto Networks acquiring CyberArk, Mitsubishi Electric acquiring Nozomi Networks, and Cisco acquiring Splunk. Each was weighed in the plan's first draft and needed no change, since tiering and the PSO's review already handle a new parent. The fourth is this revision, which feeds register findings and the dependency map refresh into each review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SCRM plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), its Periodic Review and Revision section | Real, in this repository |
| [The plan's record](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/scrm.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_scrm.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check_scrm.py), its events | Real, in this repository |
| The first annual review's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The check fails when the annual review is overdue, a trigger event has no disposition or reason, an event was decided outside its window or left undecided, or a supplier the register records under a new parent has no trigger event. Its test rejects each.
