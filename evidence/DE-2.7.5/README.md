# DE-2.7.5: Network Traffic Flow Analytics

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity consumes the Centralized Network Telemetry and Analytics Platform |

## What Was Done

A standing flow analytics dashboard now shows what the network carries. It reads the stitched session records and a daily conversation baseline, and it has five panels:

1. Top talkers over the last day, with the number of peers each reached.
2. Volume by transport and port against the baseline, with the ratio of today to usual.
3. Conversations seen for the first time in the last week.
4. Egress to destinations outside KESTREL's segments that the baseline has held for fewer than three days.
5. Sessions by the number of record types joined, which shows how much of the traffic the stitching covers.

A daily report rebuilds the baseline from the previous day's sessions. For each conversation between a segment and a destination, it keeps the days it was first and last seen, how often it appeared, and its usual daily volume. A conversation unseen for 90 days is dropped. The dashboard sits in the detections app, readable by every Splunk role, so the Platform Team, the Security Team, and the CSSP's readers see one view. It describes what is normal and raises no finding, since deciding what is malicious belongs to the detection content.

## Artifacts

| Artifact | Kind |
|---|---|
| [The flow analytics dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/network-flows.yaml), rendered to [Simple XML](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/data/ui/views/kestrel_network_flows.xml) | Real, in this repository |
| [The conversation baseline report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/network.yaml) | Real, in this repository |
| [The views check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_views.py) | Real, in this repository |
| The dashboard and baseline in a live Splunk | Notional, would exist in a live system |

## How It Was Verified

- The views check confirms the dashboard shows top talkers, the volume baseline, first-seen conversations, and unexpected egress, and that every lookup and index it reads exists or is written by a report.
- Its test proves a dashboard without egress, one with an unknown chart kind, and one sharing another's id are rejected.
- The renderer's check confirms the rendered view matches the YAML.
