# DE-1.6.2: Anomalous Behavior Alerting and Risk Scoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [DE-1.6](https://github.com/jessestarkey/Kestrel/issues/1109) |
| Issue | [#1111](https://github.com/jessestarkey/Kestrel/issues/1111) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(12) (partial) |

## What Was Done

Each principal's day is now scored against its profile, and the score accumulates. Six signals add their weights once a day, namely volume, new destinations, new sources, unusual hours, volume against peers, and a refused zone read. The running score is the previous day's times 0.7 plus the new day's, so small deviations add up over a few days and fade after a quiet week.

Three tiers act on the running score. At 40 a principal appears in the restricted behavior view, which the Security Team lead reads each working day. At 70 the Security Team investigates. A non-person entity then raises an ordinary finding, and for a person the reviewers receive a mail that names no one. At 100 the Security Team lead refers a person to the PSO.

A person's score never raises an Enterprise Security finding, since the PSO ruled that no queue every analyst reads may show one. CMP Section 11 records the weights, the decay, and the tiers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The behavior register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/behavior.yaml), scoring and visibility | Real, in this repository |
| [The scoring and alert reports](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/behavior.yaml), [the non-person detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/behavior.yaml), and [the behavior view](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/behavior-analytics.yaml) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), behavior analytics | Real, in this repository |

## How It Was Verified

- The check confirms the scoring report applies every signal at its weight and nothing else, decays the score by the register's factor, and sets each tier at its value.
- It confirms no detection reads a person's score, the view opens only to the reviewers' role, and every alert mails only the reviewers.
- The rendered alert sends no results, and CMP Section 11 states every weight and tier.
