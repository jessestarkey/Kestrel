# DE-2.4.4: Business Process Workflows Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1152](https://github.com/jessestarkey/Kestrel/issues/1152) |
| Performed by | Mission teams, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12, for workflow events |

## What Was Done

KESTREL scopes workflow logging to its two highest-consequence approval workflows. These are the analyst portal's product release and, in Phase 3, the mission plan approval.

Each step records the workflow, the object, the step, the initiator, and the principal who acted. A Splunk detection raises a workflow approved by its own initiator.

## Artifacts

| Artifact | Kind |
|---|---|
| [The log schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| [The shared logging library](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/kestrel_log.py) | Real, in this repository |
| [The application event detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/application-events.yaml) | Real, in this repository |

## How It Was Verified

- The logging check confirms each workflow names an application that writes workflow events, and records initiation, approval, modification, and completion.
- The logging test confirms the library refuses a workflow record without its initiator.
