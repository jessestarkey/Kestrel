# AI-4.12.2: Unauthorized Training Pipeline Modification Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | CM-14 (partial) |

## What Was Done

Each hour, the training-drift job compares every job the workspace ran with the signed definition its tag names. A job with no tag, or with a field that differs, fails the job.

[Two Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-pipeline.yaml) raise a failed drift job and a job written by any identity other than the ML Team's runner. The second shows how often the reviewed path is bypassed through the studio or the API.

Items to confirm on a live system:
- The activity log names a job write as the detection reads it, and studio edits appear under it, owned by the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training pipeline detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-pipeline.yaml) and the rendered Splunk apps | Real, in this repository |
| The hourly drift runs and any findings | Notional, would exist in a live system |

## How It Was Verified

- The definition test's compare cases pass, including a changed command, environment, and identity.
- Splunk's render check and check pass with the new detections and the drift job's events kept.
