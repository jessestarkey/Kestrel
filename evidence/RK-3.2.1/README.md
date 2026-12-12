# RK-3.2.1: BIA Methodology Definition and Impact Ratings

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-19, on the demo clock |
| Story | [RK-3.2](https://github.com/jessestarkey/Kestrel/issues/1560) |
| Issue | [#1561](https://github.com/jessestarkey/Kestrel/issues/1561) |
| Performed by | Program manager, with the PMO ISSE |
| Approved by | Program manager, as the charter's Approval section assigns |
| Controls supported | PM-11 (partial) |

## What Was Done

KESTREL tiers its mission processes with one method, Section 6 of the Risk Management Program Charter, which the program manager approved on 2027-11-19. Each process is scored at 1, 4, 24, and 168 hours of outage against four consequences, on the impact scale of the charter's Section 1. An outage becomes intolerable once any consequence reaches 4, and the first horizon where that happens sets the tier. The tiers carry the same recovery objectives the Contingency Plan and the tagging framework use.

The [provisional analysis](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/business-impact.yaml) scores six processes. Flying the aircraft and signing and releasing are Tier 1, collection, analysis, and partner release are Tier 2, and retraining is Tier 3. The charter had left signing and releasing out of its process list while the Contingency Plan carried it at Tier 1, so version 0.4 adds it, as decision CCB-2027-044 records. The scores stay provisional until the mission leads and Fleet Operations' operations lead confirm them in Phase 2 (RK-3.2.2).

## Artifacts

| Artifact | Kind |
|---|---|
| [Risk Management Program Charter, Section 6, Business Impact Analysis Methodology and Impact Ratings](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#6-business-impact-analysis-methodology-and-impact-ratings), version 0.6 | Real, in this repository |
| [The provisional business impact analysis](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/business-impact.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_business_impact.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_business_impact.py) | Real, in this repository |
| [Decision CCB-2027-044](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The program manager's approval record in Confluence | Notional, would exist in a live system |

**Amended 2028-01-10.** Under CCB-2027-081, the method yields two results for each process. Its recovery objective comes from the first horizon at which an outage becomes intolerable. Its mission criticality is the worse of that outage and what a wrong or compromised output would affect. SABER v2.0 renamed this activity from BIA Methodology Definition and Criticality Tiering to match, and charter Section 6 took the same title.

## How It Was Verified

- The check confirms every process's tier follows from its scores, and that the charter and the Contingency Plan list the same six processes with the same tiers. Before the charter was corrected, it failed on signing and releasing.
- The check confirms each tier's recovery objectives agree in the register, the charter, the Contingency Plan, and the tagging framework, and that every cited CCSD row exists.
- The check confirms each of the twelve landing zone segments is tagged at the tier of the most critical process that needs it, with Tier 3 for a segment no process needs. Its test rejects ten broken registers.
