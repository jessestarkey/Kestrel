# RC-1.6.2: Alert Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-31, on the demo clock |
| Story | [RC-1.6](https://github.com/jessestarkey/Kestrel/issues/1303) |
| Issue | [#1305](https://github.com/jessestarkey/Kestrel/issues/1305) |
| Performed by | Platform Team, with the Security Team for the routing |
| Approved by | Configuration Control Board |
| Controls supported | CA-7 (partial) |

## What Was Done

Each backup finding goes to its owner rather than to the security queues. `infra/backup/jobs.yaml` records the owner of every job, the Platform Team's backup operators, and the generated lookup carries that owner's queue to each finding. Routing now allows a detection to set its queue from its owner, and the Splunk check confirms every such detection does.

A finding's severity follows its system's recovery objective: high for `4h`, medium for `24h`, and low for `7d`. A fourth detection escalates a backup finding still New past its severity's interval to Owen Pritchard, the Platform Team lead. The intervals are 30 minutes for high, 4 hours for medium, and a day for low. `routing.yaml` holds the intervals and the recipient, and the Splunk check fails if the detection waits longer or escalates to anyone else.

Items to confirm on a live system:
- That Enterprise Security takes a result's severity field over the detection's default, so the lower severities apply.

## Artifacts

| Artifact | Kind |
|---|---|
| [The routing, with the owner queue and escalation](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/routing.yaml) | Real, in this repository |
| [The backup detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/backup-health.yaml) and [the job owners](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [The Contingency Plan, draft 0.7](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| A first backup finding, worked from the backup operators' queue | Notional |
