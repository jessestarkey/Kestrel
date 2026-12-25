# DE-2.4.6: APM Telemetry

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-09-24, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1154](https://github.com/jessestarkey/Kestrel/issues/1154) |
| Performed by | Platform Team, with the mission teams, the ML Team, and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-189](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The logging root now builds one workspace-based Application Insights resource, `appi-kestrel`, on the security workspace. It takes Entra ID tokens only, accepts no ingestion or queries from the internet, and joins the existing private link scope. Each first-party service sends with its own identity, which holds only Monitoring Metrics Publisher on the resource. The data center's services reach it over the circuits through the same scope.

Each service instruments with the Azure Monitor OpenTelemetry Distro and W3C trace context. A request's operation ID is then the trace ID the shared library writes, and the service name is the library's application name. The coverage register's `apm` section lists ten services and their sites, and records why the onboard detection model sends nothing. Splunk queries two five-minute summaries from the workspace into the app index, as a new `apm` source of 1 GB a day. The applications source gave up 1 GB of its estimate, so the plan stays at 480 GB. One detection raises failures that share trace IDs with security events, and another raises a service that stops sending.

## Artifacts

| Artifact | Kind |
|---|---|
| [The logging root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/main.tf), with [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/tests/logging.tftest.hcl) | Real, in this repository |
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml)'s `apm` section and [the logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/check.py), rule (9) | Real, in this repository |
| [The Splunk queries](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), [the apm source](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), and [the APM detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/apm.yaml) | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |
| Each service's instrumentation in its own code, and the first live telemetry | Notional |

## How It Was Verified

- `tofu test` in the logging root confirms the resource sits on the security workspace with shared keys and internet access off, joins the private link scope, and gives each publisher only Monitoring Metrics Publisher.
- `check.py` rule (9) fails an application with no telemetry and no reason, a site other than cloud or data center, and trace context other than W3C. It also fails shared keys, a resource outside the scope, a service with no publisher, and a query that drops the operation ID. Its test rejects eight such broken copies.
- `check_log_routing.py` confirms the queried tables reach Splunk, and the Splunk platform check confirms the plan stays within 480 GB.
- Whether the operation ID equals the library's trace ID is confirmed against the first live records.
