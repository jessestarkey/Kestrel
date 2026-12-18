# DE-2.6.2: Layer 7 Attack Attempt Capturing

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

Splunk now records the application-layer attempts the WAF's own rules do not name. The WAF's firewall log already records each rule match (Web Application Attack Monitoring), and the bot detections raise its bot blocks. Three new detections read Application Gateway's access log, which records every request the gateway evaluated:

1. **Malformed or smuggled requests.** A client whose requests the gateway refused as malformed, or who used an HTTP version no KESTREL client uses. Conflicting length headers and legacy protocol versions are how request smuggling and protocol abuse are attempted.
2. **Automation tools.** A request carrying a scanner's or scripting library's user agent, or none, that an application answered rather than blocked.
3. **Distributed credential stuffing.** Sign-in requests to one application failing from 20 or more addresses at once, each staying under the per-client limit. The sign-in paths come from the WAF register through a lookup the renderer generates.

Each finding names its source address and the pattern it matched, so every attempt becomes a record carrying both. The detections only record and raise, so the boundary's enforcement claims are not reopened.

Items to confirm on a live system:
- The access log's refused requests carry an empty ServerRouted value and the HTTP version as written, checked against the first records, owned by the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The edge attack detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/edge-attacks.yaml) | Real, in this repository |
| [The sign-in path lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/lookups/kestrel_sign_in_paths.csv), rendered from [the WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml) by [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| The findings in Enterprise Security | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check confirms each detection has a severity with routing, a security domain, a schedule, suppression fields, and a drilldown.
- The views check confirms every lookup the detections read is generated, and its test proves twelve broken copies are rejected.
- The renderer's check confirms the rendered apps match the YAML.
- Microsoft's AGWAccessLogs table reference confirms the columns the searches read, among them ClientIp, HttpStatus, HttpVersion, UserAgent, ServerRouted, and OriginalRequestUriWithArgs.
