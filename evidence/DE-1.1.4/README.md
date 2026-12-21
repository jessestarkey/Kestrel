# DE-1.1.4: Alert Quality Optimization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Alert quality is now measured each week instead of judged by feel. Each Monday the Alert quality by rule report counts every rule's findings over the last 30 days. It splits them by how they closed, as an incident, as explained, or as a false positive, under IRP Section 2. It also counts how many shared an incident record with another rule's finding, and the median minutes to disposition.

The quality script reads the report and proposes at most one action per rule. A rule whose false positives reach half its findings is rewritten or suppressed. One whose findings mostly share an incident with another rule is merged with it. One whose findings were all explained, with no incident, moves to the review queue. Finally, one whose median disposition runs past its severity's target is flagged for attention. Rules with fewer than 10 findings are left alone. The weekly detection review decides each proposal, and every change is a merge request.

Items to confirm on a live system:
- That Enterprise Security's closing status labels match the three the register names, confirmed by the Security Team before the first report in 2029-01.

## Artifacts

| Artifact | Kind |
|---|---|
| [The quality thresholds in the native detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/native.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_native.py) | Real, in this repository |
| [The quality script](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/alert_quality.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/test_alert_quality.py) | Real, in this repository |
| [The Alert quality by rule report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/alert-quality.yaml) | Real, in this repository |
| [CMP Section 11, alert quality](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| Each week's report and the review's decisions | Notional, would exist in a live system |

## How It Was Verified

- The quality test runs eight notional rules, built from the register's own thresholds, and confirms each gets the action the thresholds call for.
- The native detection check confirms the thresholds are set, every severity routing.yaml knows has a disposition target, and the report exists. Its test rejects a missing target, an unknown report, and a rate above one.
