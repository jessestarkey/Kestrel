# RK-1.5.3: Security Assessment Plan Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-1.5](https://github.com/jessestarkey/Kestrel/issues/1522) |
| Issue | [#1525](https://github.com/jessestarkey/Kestrel/issues/1525) |
| Performed by | SCA, with the Security Team (ISSM) for access and evidence |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The plan now has a fixed re-approval date and three revision triggers the check enforces. The AO re-approves SAP-2029-01 by 2029-12-18, within twelve months of its approval, and the plan governs every calendar cycle opening before then. The SCA revises it sooner when the AO retailors the control set, when a change meets a reauthorization trigger, or when a report shows a procedure that reached no determination.

Retailoring reaches the plan through the SCTM. The check compares the SCTM's scope with the recorded scope and fails with the controls added and dropped, so a revision starts from a diff. Each revision names its trigger and the record behind it, and the AO approves it again. A material change must name a trigger the Ongoing Authorization page lists. The check also fails when any cycle opening within 90 days has no approved plan, so a lapse shows a quarter ahead.

No revision has been needed yet. The first annual re-approval is scheduled on the board.

## Artifacts

| Artifact | Kind |
|---|---|
| [The re-approval date and revision triggers](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_assessments.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_assessments.py) | Real, in this repository |
| [The Security Assessment Plan page](https://github.com/jessestarkey/Kestrel/wiki/Security-Assessment-Plan), Section 3 | Real, in this repository |
| Each revision of the plan in eMASS | Notional, would exist in a live system |
| [The full text of SAP-2029-01-R1](delivery-sap-2029-01-r1.md), re-furnished by the SCA on 2030-08-28 with [its cover note](delivery-sap-2029-01-r1-cover.md). It is a copy of the approved plan and changes no approval date | Notional delivery |

## How It Was Verified

The check passes on the committed record. Its test rejects a revision with no known trigger, a material change outside the reauthorization triggers, and a revision the AO did not approve. It also rejects a re-approval more than a year out, a re-approval date already passed, an SCTM scope changed since the review, and a cycle no plan governs.
