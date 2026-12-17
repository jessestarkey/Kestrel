# CO-2.1.3: ConMon Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [CO-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE |
| Approved by | The ISSM, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log). The AO decides each change with the full plan, DATE-PENDING |
| Controls supported | CA-7(3) (partial) |

## What Was Done

The ISSM and the PMO ISSE reviewed the interim Continuous Monitoring Plan on 2028-06-30. They read all 36 metrics against their producing outcomes, and every metric marked Phase 1 reports from an outcome with evidence filed. They proposed six changes for the AO, who decides them with the full plan. Two owners disagree with what was built: the Contingency Plan has the Platform Team run restore tests, and failed backup jobs route to each system's owner. Three metrics are added for Phase 2 work, and the plan's source versions are rechecked.

The six-monthly trend analysis starts six months after the full plan's approval, so none is due yet. The plan's Section 5 now points to the review record, and its check fails when a review or an analysis falls overdue.

## Artifacts

| Artifact | Kind |
|---|---|
| [`reviews.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/reviews.yaml), the 2028-06-30 review and its six changes | Real, in this repository |
| [The ConMon review check](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/check_reviews.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/test_check_reviews.py) | Real, in this repository |
| [The Continuous Monitoring Plan](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan), Section 5 and the Appendix | Real, in this repository |
| The AO's decision on each change | Notional, with the full plan |

## How It Was Verified

- The check passes with all 36 metrics read and no analysis due.
- Its test passes 15 cases, rejecting a review that skipped metrics, an approval without the AO's decision, and a gap between analyses once the full plan is approved.
- The existing ConMon plan check still passes.
