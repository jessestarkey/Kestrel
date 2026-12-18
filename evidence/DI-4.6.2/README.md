# DI-4.6.2: Platform/Application Configuration Compliance Dashboard/Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

A platform configuration compliance dashboard in Splunk now shows the platform monitor's results, for managed services and application hosting. It has the same four panels as the compute and storage dashboards. They show conformance by owning team and spoke, open findings by severity, open findings oldest first with their deadlines, and findings resolved in the last 30 days.

The Splunk render writes it from the configuration monitoring register, and the register check holds it to the same audience.

## Artifacts

| Artifact | Kind |
|---|---|
| [The configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml) | Real, in this repository |
| [The dashboard writer](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/dashboards.py) | Real, in this repository |
| [The rendered dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/data/ui/views/kestrel_platform_configuration_compliance.xml) | Real, in this repository |
| The dashboard populated with live results | Notional, would exist in a live system |

## How It Was Verified

- The Splunk render writes the dashboard, it parses as XML, and `render.py --check` matches it.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6.
