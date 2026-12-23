# AI-7.4.2: Feedback Volume/Rate-Based Skewing Attack Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-7.4](https://github.com/jessestarkey/Kestrel/issues/872) |
| Issue | [#874](https://github.com/jessestarkey/Kestrel/issues/874) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

The feedback channel now has a baseline and three Splunk detections on the applications source's feedback records. The first finds an hour four standard deviations above the 28-day hourly mean, with at least 50 records. The second finds one submitter holding at least 10% of a model's 28-day retraining window. The third finds submitters first seen in the last 14 days who together hold at least 20%.

Each alert measures a share of the window rather than a fixed count, so a slow campaign of plausible records is still seen. The detections depend on the sibling activity's authentication, which gives every record a submitter to correlate.

The recorded cap on one submitter is 25% of a snapshot, which the poisoning screen already enforces at assembly. The check holds the two values equal. The ML Team adjudicates each alert with the Security Team, and with any input drift finding on the same model.

Items to confirm on a live system:
- The alert thresholds against the first month of live feedback, once the endpoints carry traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The feedback channel detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/feedback-channel.yaml) | Real, in this repository |
| [The feedback register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/feedback.yaml), monitoring section | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration), feedback channel monitoring | Real, in this repository |

## How It Was Verified

- The check confirms each detection uses the register's thresholds and reads the feedback records, and fails a looser share, a missing cohort detection, and a cap that differs from the screen's.
- The Splunk render and its check pass with the new detections.
