# DE-3.1.5: Dashboard Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#1182](https://github.com/jessestarkey/Kestrel/issues/1182) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-138](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-7 (full), AU-7(1) (full) |

## What Was Done

The security operations dashboard is the SIEM capability's Visualize instance. It shows what KESTREL is detecting rather than what it can detect, in three bands read from the top.

Ingestion health comes first, as the design asks, since a silent source makes every other panel look calmer than it is. One panel lists every configured source from the source register with the time since its last record, matched by sourcetype where the source names one and by index otherwise. A second compares yesterday's licensed volume for each index with the planned volume of its sources. Both read a lookup render.py builds from the source register, so a new source appears on the view when it is registered.

The live queue comes next. A chart counts open findings by queue and age, and a table lists the oldest open critical and high findings with their owner. The posture band that the ISSM and the program manager read comes last. It shows findings raised by severity and week, the median hours from a finding to its disposition, and how many configured sources are receiving now. It also shows the improvement items from lessons-learned reviews and exercises, with their closure rate.

Every role the detections app grants may open the view, which includes the CSSP's readers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dashboard definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/security-operations.yaml) | Real, in this repository |
| [The rendered dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/data/ui/views/kestrel_security_operations.xml) and [the source lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/lookups/kestrel_sources.csv), written by [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [The views check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py) and its test | Real, in this repository |
| The dashboard populated with live findings and volumes | Notional, would exist in a live system |

## How It Was Verified

- The views check confirms the dashboard shows ingestion health per source, volume against the plan, the finding queue by age, response times, and the improvement items. It also confirms every lookup and index the dashboard reads is defined. Splunk's own indexes, such as _internal, are now accepted.
- Its test rejects an operations view without ingestion health and one without improvement items, beside the earlier dashboard cases.
