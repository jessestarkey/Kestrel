# AI-6.4.2: Risk Acceptance Log Audit Trail Maintenance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

The [acceptance event tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptance_events.py) turns every change to the risk acceptance register into audit events. A creation, a decision, a modification, a review, each extension, an expiry, a closure, and a reopening each become one event. An extension is its own event, so an acceptance extended many times never looks like one granted for a year.

The risk-acceptance-events job in the [findings template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/findings.gitlab-ci.yml) runs on every merge that changes the register. It sends one record per event through the shared logging library to Splunk's app index. The [logging schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) gains a risk-acceptance class for them, and two [detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/risk-acceptance.yaml) raise a second extension without the AO and a change with no new decision.

The merge request that changes the register also syncs the [event ledger](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptance-events.yaml). The check replays the ledger and fails when it does not reproduce the register's status, reviews, extensions, and expiry. The ledger began with this activity, so the events for existing entries were backfilled from the register's own dates and are marked as such.

## Artifacts

| Artifact | Kind |
|---|---|
| [The acceptance event tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptance_events.py) | Real, in this repository |
| [The event ledger, with its backfilled events](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptance-events.yaml) | Real, in this repository |
| [The risk-acceptance event class](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The audit trail detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/risk-acceptance.yaml) | Real, in this repository |
| [The risk-acceptance-events job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/findings.gitlab-ci.yml) | Real, in this repository |
| Events received in Splunk | Notional, from the first merge after this batch |

## How It Was Verified

- The test replays the committed ledger to the register, then fails a review, a closure, and a new entry made without events.
- Syncing adds only the missing events, three extensions become three events, and the replayed expiry is the last extension's.
- It fails a deleted entry and an unknown action, and every event builds a record the shared logging library accepts.
- The Splunk render and its check pass with both detections.
