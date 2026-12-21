# DE-2.4.7: Application Security Event Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.4](STORY-PENDING) |
| Issue | ISSUE-PENDING |
| Performed by | Mission teams and ML Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12, for application security events |

## What Was Done

Security events are their own class in the log schema, apart from the request log. Each application records authentication failures, authorization denials, input rejections, session anomalies, and privileged actions, each with its reason.

Splunk detections raise a user denied across several applications, input rejections from one source, session anomalies, and records failing the schema.

## Artifacts

| Artifact | Kind |
|---|---|
| [The log schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The shared logging library](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/kestrel_log.py) | Real, in this repository |
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| [The application event detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/application-events.yaml) | Real, in this repository |

## How It Was Verified

- The logging check confirms every application in the coverage register writes security events, including the ones with no user interface.
- The logging test confirms the library refuses a security record without its reason.
