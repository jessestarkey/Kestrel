# RK-3.2.3: BIA Periodic Review and Update

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Dana Whitfield, program manager |
| Approved by | Program manager, with the board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-11 (partial) |

## What Was Done

The analysis now records its review rules. Every process is reviewed each year, so no rating is older than the estate it describes. An affected process is also rerun on four triggers. They are a mission change a lead reports, and an intake request that adds or retires an application or AI use case. They also include a board decision that changes a system it depends on, and a new partner nation, payload, or operating site.

The register records each trigger event, the processes it affects, and when each was rerun. A rerun that moves an objective or rating also reruns Recovery Objective Definition, the Contingency Plan's Section 1, and the asset criticality tags. No trigger has occurred since the full analysis.

## Artifacts

| Artifact | Kind |
|---|---|
| [`business-impact.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/business-impact.yaml), the review block | Real, in this repository |
| [The business impact check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_business_impact.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_business_impact.py) | Real, in this repository |
| [The Risk Management Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter), Section 6, Review | Real, in this repository |

## How It Was Verified

- The check passes with every process reviewed within 365 days of the demo clock.
- Its test rejects a review older than the cadence, a trigger with no rerun, and a moved objective whose follow-ups are incomplete. It passes 30 broken cases in all.
