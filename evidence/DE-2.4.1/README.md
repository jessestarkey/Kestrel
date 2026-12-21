# DE-2.4.1: Web Application Activities Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1149](https://github.com/jessestarkey/Kestrel/issues/1149) |
| Performed by | Mission teams and ML Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12, for application-tier events |

## What Was Done

Every first-party web application logs through the shared logging library, which writes the web events the log schema lists. These are requests, session starts and ends, sign-ins and sign-outs, authorization decisions, state changes, and exports.

Each record carries the acting user, the source address, the outcome, and the route, and the library refuses a record without them. The coverage register names the classes each application writes, and every application the edge fronts writes web and security events.

## Artifacts

| Artifact | Kind |
|---|---|
| [The log schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml) | Real, in this repository |
| [The shared logging library](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/kestrel_log.py) | Real, in this repository |
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| [The logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/check.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, application logging | Real, in this repository |

## How It Was Verified

- The logging check confirms every first-party inventory record and every first-party application the edge fronts has a coverage entry that writes web events.
- The logging test confirms the library refuses a web record without its route, and drops a password or token from any record before it is sent.
