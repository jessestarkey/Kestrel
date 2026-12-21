# DE-2.4.3: Serverless Function Execution Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1151](https://github.com/jessestarkey/Kestrel/issues/1151) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12, for serverless function events |

## What Was Done

A new Azure Policy definition in the resource logging initiative deploys diagnostic settings on every function app, sending its function execution logs to the security workspace. The logging root exports the table, and Splunk routes it to the application index.

KESTREL code in a function app uses the library's invocation wrapper, which records the trigger, the execution identity, the duration, and the outcome of each run. The first function apps arrive with the feedback endpoints in Phase 3, so the Splunk source waits until then.

## Artifacts

| Artifact | Kind |
|---|---|
| [The function app logging definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-function-apps.json) | Real, in this repository |
| [The log table map](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/log-tables.yaml) | Real, in this repository |
| [The shared logging library](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/kestrel_log.py) | Real, in this repository |
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| The first function app's records in Splunk | Notional, in Phase 3 |

## How It Was Verified

- The logging check confirms the definition is in the resource logging initiative, targets function apps, and that its table is routed to Splunk.
- The log routing check confirms the table is exported, and the logging test confirms the wrapper records duration and an error outcome.
