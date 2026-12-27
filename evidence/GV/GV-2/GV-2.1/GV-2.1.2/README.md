# GV-2.1.2: Policy Review and Approval Cadence

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.1](https://github.com/jessestarkey/Kestrel/issues/1374) |
| Issue | [#1376](https://github.com/jessestarkey/Kestrel/issues/1376) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Program manager, for the charter's Section 1, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-1 (partial) |

## What Was Done

The ISSM set one review cadence for every tier and named the triggers that force an earlier review. Every document is reviewed within 365 days of the date of its current version. It is reviewed earlier on any of six triggers: a boundary change, a re-categorization, the AO's retailoring of the control set, a serious incident, an assessment finding against the document, or a significant change. A review that changes nothing still adds a row to the version history, so the page's date records the review. The approving authority for each tier is the one the tier table already names. The program manager approves the policy, and the ISSM approves a procedure. The Configuration Control Board approves a standard unless the AO reserves it.

The policy framework check now reads the date of every page in the document register. It fails when a page is past its review date, and reports each review that falls due within 30 days, which the ISSM sends to the owner. When the cadence was set, one document was already past a year: the Privacy Program Charter and Policy, version 0.2 of 2026-11-26, which no one had reviewed since. The register schedules its first review for 2028-09-29 rather than treating it as overdue, and the check holds that date. The check also confirms that each standard's page names the authority its tier requires, or the AO where the AO reserves approval, as it does for the ConMon plan and the rules of behavior.

## Artifacts

| Artifact | Kind |
|---|---|
| [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml), its `lifecycle.review` block and the privacy charter's `review_due` | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), rules (6) and (7), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1, Review and approval | Real, in this repository |
| The yearly review cycle on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The check passes on the committed pages, with no review past due.
- Its test rejects a cadence longer than a year and a trigger the charter does not state. It also rejects an overdue page with no first review, a first review scheduled in the past, and the AO-approved rules registered as board-approved.
