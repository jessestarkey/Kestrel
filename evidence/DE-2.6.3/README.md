# DE-2.6.3: API Abuse Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

API abuse is now tracked per caller. Every call reaches API Management from the edge, so the caller address in its log is always the edge's own. The edge root now adds API Management's service diagnostic, which logs every call with the client certificate fingerprint the edge verified, at 100 percent sampling and with no request body.

Three new detections follow one caller across the partner API:

1. **Repeated authorization failures.** One certificate refused on ten or more calls, or on five or more object identifiers. This comes first, since it reveals object-identifier enumeration.
2. **Sequential identifiers or bulk records.** A run of numeric identifiers in close sequence, or 300 distinct records in fifteen minutes, whatever the responses.
3. **Sustained throttling.** A caller refused by its rate limit or quota in most five-minute windows of an hour.

The existing API gateway detections still raise refusals per API. Each new finding names its caller and pattern, and records every refused attempt without acting on it.

Items to confirm on a live system:
- The fingerprint header appears in RequestHeaders as the diagnostic logs it, checked against the first records, owned by the Platform Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API Management diagnostic](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/api-management.tf) and [the edge root tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/tests/edge.tftest.hcl) | Real, in this repository |
| [The API abuse detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/api-abuse.yaml) | Real, in this repository |
| The findings in Enterprise Security | Notional, would exist in a live system |

## How It Was Verified

- The edge root's OpenTofu tests confirm the diagnostic samples every call, always logs errors, records the fingerprint header, and logs no body.
- The Splunk check confirms each detection's routing, schedule, suppression, and drilldown. The renderer's check confirms the rendered apps match the YAML.
- Microsoft's ApiManagementGatewayLogs table reference confirms the RequestHeaders, ResponseCode, LastErrorReason, OperationId, and Url columns the searches read.
