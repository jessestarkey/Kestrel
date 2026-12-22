# CO-4.1.4: Privacy Program Periodic Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer), Mei Hartigan |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PT-1 (full), PM-18 (full), PM-5(1) (full) |

## What Was Done

The privacy officer reviews the charter, the policy and procedures, the role and steward assignments, the inventory, and the request log each year, counted from the charter's approval. The review asks whether the procedures still match how KESTREL operates. Whether people follow them is the internal audit's question.

A system whose processing has outgrown its assessment goes to the PIA's reassessment, and a gap such as an unfunded steward position goes to the risk register. The first review is scheduled as a recurring cycle, due within a year of the charter's approval.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy program record](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/program.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_program.py) and its test | Real, in this repository |
| [The Privacy Program Charter and Policy, Periodic Review and Revision](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Program-Charter-and-Policy#periodic-review-and-revision) | Real, in this repository |

## How It Was Verified

- The check fails once a year passes from the charter's approval, or from the last review, without a review recorded.
- It fails if a recorded review skipped any part of the program the record lists.
