# GV-5.3.3: SSP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [GV-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE, and the team leads |
| Approved by | The ISSM, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PL-2 |

## What Was Done

The ISSM reviewed SSP 0.96 on 2028-06-30 against what Phase 1 built, with the PMO ISSE and each capability's team lead. The SSP describes Phase 1 as built apart from nine changes, none of which changes a control's status or the boundary. Section 8 names only the first categorization concurrence, and ends with two periods. The board snapshot is dated eighteen months before the SSP. Five narratives carry stale dates or tenses, among them the PostgreSQL date and the partner agreements' date.

The review changed no SSP version or history row. Each change waits for a later SSP version, which will name it, or a recorded decline. Two of the nine, in the GV-4 and RK-1 narratives, are drafted in the narrative files for that version. The check fails when a year passes without a review, or when a change is marked made without the version that made it.

## Artifacts

| Artifact | Kind |
|---|---|
| [`reviews.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/reviews.yaml), the 2028-06-30 review and its nine changes | Real, in this repository |
| [The SSP review check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/check_reviews.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/test_check_reviews.py) | Real, in this repository |
| [The SSP](https://github.com/jessestarkey/Kestrel/blob/main/docs/06-ssp/index.md), Section 9, read against the review | Real, in this repository |
| The review meeting with the team leads | Notional |

## How It Was Verified

- The check passes on SSP 0.96 with nine changes still proposed.
- Its test passes 14 cases, rejecting a stale review, a version the history lacks, a change naming a missing file, and a made change with no version.
- Each finding was confirmed by reading the generated SSP and its sources, such as the categorization record's second concurrence and ACC-2028-004's extension.
