# AI-4.16.2: Audit Log Retention and Review Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.16](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the ISSO |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A model can serve longer than Splunk keeps records, so the sign job now attests each run's record to its model. That copy lasts while the model or a rollback target stays in the registry, beside Splunk's 30-month archive.

An ISSO reads a weekly review listing each run's submitter, status changes, and cancellations, and looks for the sequences the register names. An unexplained sequence opens an incident under the IRP, owned by the ML Team lead. The ISSO and the ML Team lead review the workflow each quarter.

Items to confirm on a live system:
- The first weekly review, owned by the ISSO, once training jobs run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training audit detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-audit.yaml) | Real, in this repository |
| Weekly review records and quarterly workflow reviews | Notional, would exist in a live system |

## How It Was Verified

- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) requires the sign job to attest the run record and the weekly review to be scheduled, and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) rejects a monthly review.
