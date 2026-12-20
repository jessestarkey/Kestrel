# AP-5.6.2: Unified Risk Scoring and Prioritization View

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the aggregation carries the outcome's RA-5(6) and RA-5(10) mappings |

## What Was Done

The Unified Vulnerability Dashboard shows the ranked queue in the order it is worked, the exposure paths, the findings by tier and team, and the trend across runs. The rank comes from the enterprise remediation ranking, starting each finding from its VPMP tier.

A ticket keeps the tier the tiering job set, and a first-party finding is tiered on the same table from its intake record. Criticality comes from the inventory. A finding with no criticality on record takes the highest weight and is flagged.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/vulnerability-posture.yaml) | Real, in this repository |
| [The ranking model](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.yaml) | Real, in this repository |
| [The findings run](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/aggregate.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, ranking | Real, in this repository |

## How It Was Verified

- The findings test confirms the order is exactly the enterprise ranking's order, and that the run carries no weights of its own.
- It confirms a ticket keeps its tier, a first-party finding is tiered on the VPMP table, and a host takes criticality from the Assets export.
- The view check confirms every lookup and index the dashboard reads is defined.
