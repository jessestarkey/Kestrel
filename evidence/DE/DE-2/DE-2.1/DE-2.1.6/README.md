# DE-2.1.6: Audit and Accountability Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-27, on the demo clock |
| Story | [DE-2.1](https://github.com/jessestarkey/Kestrel/issues/1126) |
| Issue | [#1132](https://github.com/jessestarkey/Kestrel/issues/1132) |
| Performed by | Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-1 (partial) |

## What Was Done

The audit and accountability procedures are CMP Section 15. They cover choosing what to log, collecting it, keeping it, protecting it, reviewing it, and responding when logging fails. They carry out the audit and accountability policy for every logging outcome, and the Security Team reviews them each year and after any change to the logging platform.

Writing the failure procedure showed that nothing would notice a source that stopped sending. A new detection, Log source gone silent, raises a Medium finding when a host that sent records in the last week sends none for an hour.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 15](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures), version 0.16 | Real, in this repository |
| [The platform health detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/platform-health.yaml) | Real, in this repository |
| [Decision CCB-2027-068](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The Splunk check confirms the new detection has a severity, a security domain, a schedule, suppression fields, and a drilldown that brings back its records.
- The procedures name only detections and plans that exist in this repository.
