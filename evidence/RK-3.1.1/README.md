# RK-3.1.1: Enterprise Remediation Ranking Model

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-4 (partial) |

## What Was Done

The PMO ISSE built the ranking on the records that already rate each finding, rather than a parallel scale. A vulnerability starts from its VPMP remediation tier, from CISA BOD 26-04's decision model, at the floor score of the Section 1 rating the tier corresponds to. A register risk starts from its own Section 1 score. Known exploitation and exposure therefore count once, through the tier.

Three classes are worked in order. Directive deadlines come first, by date. Next come `3-day-triage` findings and known exploited flaws on public-facing, Tier 0, or fleet assets. Everything else follows by priority score, which is the base score times a tolerance weight and a mission criticality weight, divided by an effort factor. Ties go to the earlier deadline, then the older finding, then the record ID.

Building it found a stale rule. Section 5's draft weighted criticality by asset Tier 1, 2, and 3, a scale the business impact analysis no longer gives, since it rates mission criticality in four named ratings. It also double-counted known exploitation and exposure already inside the VPMP tier. Both are corrected, and the VPMP's order-of-work paragraph now matches.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ranking model](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_ranking.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_ranking.py) | Real, in this repository |
| [ranking.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.py) and [a sample queue](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/fixtures/ranking-sample.yaml) | Real, in this repository. The sample is Notional. |
| [Risk Management Program Charter, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#5-enterprise-remediation-ranking-model), with tables written by [ranking.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.py) | Real, in this repository |
| [VPMP, Section 2's order of work](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#2-risk-based-prioritization) | Real, in this repository |

## How It Was Verified

- The test ranks a sample queue and confirms a directive comes first whatever its score, then the triage finding and the known exploited Tier 0 flaw, then the rest by score. It also confirms a known exploited fleet flaw joins the second class and more effort lowers a score.
- The check fails if the model stops scoring every VPMP tier, scores a faster tier below a slower one, weights a criticality rating the analysis does not give, or reorders the classes. Its test rejects each, and `ranking.py --wiki --check` confirms Section 5 matches the model.
