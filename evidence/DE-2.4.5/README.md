# DE-2.4.5: Structured Application Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1153](https://github.com/jessestarkey/Kestrel/issues/1153) |
| Performed by | Platform Team, with the mission teams and ML Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-3, AU-3(1), and AU-3(3) |

## What Was Done

The log schema fixes the fields every application record carries: the time with its offset, the application, release, environment, host, event class, action, result, user, source, and a W3C trace ID. It also lists the fields no record may carry, such as passwords, tokens, bodies, and prompts.

The shared logging library, published as kestrel-log, enforces the schema. In development and test a bad record raises an error, and in production the library sends a schema violation in its place.

## Artifacts

| Artifact | Kind |
|---|---|
| [The log schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The shared logging library](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/kestrel_log.py) | Real, in this repository |
| [The parsing settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| [The logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/check.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, application logging | Real, in this repository |

## How It Was Verified

- The logging check confirms the schema holds the AU-3 fields and that its sourcetype, index, and time format match Splunk's parsing.
- The logging test confirms the library drops forbidden fields at any depth and turns a bad production record into a schema violation.
