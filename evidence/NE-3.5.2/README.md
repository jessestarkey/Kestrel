# NE-3.5.2: Malicious DNS Activity Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(18) (partial) |

## What Was Done

Splunk now analyzes the resolvers' query records for DNS abuse, with three detections:

1. **Tunneling by long labels.** A host sending 20 or more distinct labels of 40 or more random characters under one parent domain in fifteen minutes.
2. **Tunneling by cardinality.** More than 200 distinct names under one parent in fifteen minutes, or more than 100 TXT or NULL lookups, which carry payload in the answer.
3. **Beaconing.** A host asking for one name at least 24 times in four hours at an interval whose deviation is under a tenth of its mean.

Each finding names the host and the parent domain, and goes to the central telemetry platform's triage queue. A parent domain whose normal traffic looks like abuse may be quieted for named detections only, never for all three, through the DNS register's `abuse_monitoring` list. The renderer writes that list into a lookup the searches read. The list starts empty, since a parent is quieted only after a finding about it is explained.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS abuse detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/dns-threats.yaml) | Real, in this repository |
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), `abuse_monitoring`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py) | Real, in this repository |
| [The quieted parent lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/lookups/kestrel_dns_quiet_parents.csv), rendered by [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [CMP, Section 12, DNS and Email Authentication Architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#12-dns-and-email-authentication-architecture) | Real, in this repository |
| The findings in Enterprise Security | Notional, would exist in a live system |

## How It Was Verified

- The DNS check confirms each quieted parent names its reason, its decision, and some but not all of the detections, and its test proves two broken entries are rejected.
- The Splunk check confirms each detection's routing, schedule, suppression, and drilldown. The views check confirms the lookup they read is generated.
