# NE-2.8.3: Link-Anomaly and Jamming-Indicator Monitoring and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5(3) (partial), SC-40 (partial) |

## What Was Done

Each ground control station now alarms on six link health indicators, with thresholds set in the datalink register. They are carrier lock lost for 5 seconds, a bit error rate of 1.0e-5, a 10 dB signal-to-noise drop, 2 percent undecodable frames, and any tag failure or replay. The station writes a link health record whenever one crosses its threshold.

The records reach Splunk through a new source, `station-link-health`, over the IT/OT DMZ's relays. Two detections raise them to a new queue, the fleet operations watch, which the shift lead and the on-call analyst see together. The first raises jamming and interference patterns at high severity. The second raises any tag failure or replay at critical severity, since noise produces neither.

Both detections sit in the human-only list, so no playbook acts on them. The station manufacturer delivered the record format, filed beside this record. A bench case raises noise on the attenuator until carrier lock drops, and expects an alarm and a record for every indicator crossed.

Items to confirm on a live system:
- The record's field names on the spare station's first records, which the detections assume.
- That the operations console shows the fleet operations watch at each site.
- Each site's thresholds, tuned against its own RF environment when the fleet integrates.

## Artifacts

| Artifact | Kind |
|---|---|
| [The datalink register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/datalinks.yaml), monitoring section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_datalinks.py) | Real, in this repository |
| [The datalink detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/datalink-links.yaml) | Real, in this repository |
| [The Splunk source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), `station-link-health`, and [routing](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/routing.yaml), `fleet-operations-watch` | Real, in this repository |
| [The station manufacturer's delivery](delivery-link-health-format.md) | Notional |
| The first link health records from the spare station | Notional, would exist in a live system |

## How It Was Verified

- The datalink check confirms every indicator has a positive threshold, the first detection tests each at that threshold, and tag failures and replays alarm at the first one.
- It confirms the source exists and both detections are in the human-only list.
- The Splunk platform check confirms the source's index, parser, and timestamps, and the render check confirms the rendered searches match.
