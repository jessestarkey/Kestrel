# DE-2.4.2: API Gateway Operations Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [DE-2.4](https://github.com/jessestarkey/Kestrel/issues/1148) |
| Issue | [#1150](https://github.com/jessestarkey/Kestrel/issues/1150) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12, for API gateway events |

## What Was Done

API Management logs every request it handles, with no sampling, to the security workspace, and Splunk reads the gateway table from the edge index. Each record carries the route, method, status, latency, and the policy step that refused a call.

The gateway policy now writes a trace record with the calling partner nation, the API, and the operation. The calling principal is then on the record, beside the client certificate fingerprint the edge sets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| [The gateway policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/policies/global.xml.tftpl) | Real, in this repository |
| [The logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/check.py) | Real, in this repository |
| [The API abuse detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/api-abuse.yaml) | Real, in this repository |

## How It Was Verified

- The logging check confirms the gateway diagnostic samples every request and the trace record names the caller at a severity the diagnostic keeps.
- The logging test confirms a copy with sampling below 100 percent, or without the caller in the trace, is refused.
