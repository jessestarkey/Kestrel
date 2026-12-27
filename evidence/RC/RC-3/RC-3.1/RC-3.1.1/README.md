# RC-3.1.1: RTO/RPO Determination per Recovery Tier

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-03, on the demo clock |
| Story | [RC-3.1](https://github.com/jessestarkey/Kestrel/issues/1322) |
| Issue | [#1323](https://github.com/jessestarkey/Kestrel/issues/1323) |
| Performed by | Program Office (program manager), with the Platform Team |
| Approved by | Program manager, recorded by the Configuration Control Board |
| Controls supported | CP-2(3) (full), CP-9 (partial) |

## What Was Done

Each criticality tier has a recovery time and a recovery point, derived from the provisional business impact analysis. Tier 1 has 4 hours and 15 minutes, Tier 2 has 24 hours for both, and Tier 3 has 7 days and 24 hours. Each tier's recovery time is the point at which its processes become intolerable. Each recovery point is how much of that tier's work can be lost and redone, and the basis for each figure is recorded beside it. Flying the aircraft becomes intolerable within the first hour, sooner than Tier 1's recovery time, so it names the Contingency Plan's manual fallback instead.

**Amended 2028-01-10.** Under CCB-2027-081, the three tiers became the `4h`, `24h`, and `7d` recovery objectives, with the same figures. They come from outages alone and are kept separate from mission criticality, so an integrity rating never changes a backup schedule. SABER v2.0 renamed this activity from RTO/RPO Determination per System/Data Criticality Tier to match.

The program manager, Dana Whitfield, approved the objectives on 2028-01-03 as provisional, until the full analysis confirms them in Phase 2 (RK-3.2.2). The Contingency Plan's Section 3 records them with their basis, and its Section 1 sets each tier's backup frequency against them. Tier 3 had been backed up weekly, which could lose up to seven days against a 24-hour recovery point, so draft 0.3 backs it up daily.

## Artifacts

| Artifact | Kind |
|---|---|
| [The business impact analysis and its objectives](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/business-impact.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_business_impact.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_business_impact.py) | Real, in this repository |
| [The Contingency Plan, draft 0.3](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Sections 1 and 3 | Real, in this repository |
| [Decision CCB-2027-073](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The program manager's approval record in Confluence | Notional, would exist in a live system |

## How It Was Verified

- The check fails if a tier's recovery time is later than the point at which one of its processes becomes intolerable, unless that process names a fallback the Contingency Plan lists.
- It fails if a tier's backups run less often than its recovery point. Before draft 0.3, it failed on Tier 3.
- It fails if an objective has no basis, if the program manager has not approved the objectives, or if provisional objectives name nothing that confirms them. Its test rejects 17 broken cases, each for its own reason.
