# DE-2.7.4: Network Event Correlation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no independent claim and does not reopen SI-4(16) |

## What Was Done

A scheduled Splunk report now stitches the records describing one connection into a single record. Every ten minutes it reads five record types for the window ten to twenty minutes back:

1. The firewalls' traffic logs, which carry the session, the matched rule, the user, and both sides of any address translation.
2. The firewalls' URL logs, for web sessions.
3. The Corelight sensors' connection records.
4. The cloud flow analytics from traffic analytics.
5. The resolvers' answers, which name each destination.

Each record is keyed on its source, destination, port, and transport, and on the translated tuple as well where the firewall rewrote it. Records seen on both sides of a translation therefore join one session. The report tags each end with its segment and site from the segment lookup, and writes the stitched record to the network index as a summary, which is not counted against the license. Detection content and the CSSP read one account of each connection rather than four fragments.

However, the stitching runs in Splunk after the records arrive, not on the forwarders before them, so each raw record is still indexed on its own. The SADD's "before forwarding" is met for downstream analysis, which reads only the stitched record.

Items to confirm on a live system:
- The Palo Alto, Corelight, and Microsoft add-ons' field names for translated addresses, sessions, and connection identifiers match the search, checked against the first records, owned by the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The stitched session report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/network.yaml), rendered by [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) into [the detections app](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| [The views check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_views.py) | Real, in this repository |
| The stitched session records | Notional, would exist in a live system |

## How It Was Verified

- The views check confirms the report joins the traffic and URL logs, the sensors' records, the flow analytics, and the resolvers' answers, keys translated addresses, and writes into a defined index.
- Its test proves twelve broken copies are rejected, among them a report without the sensors, one that ignores translation, and one that collects nowhere.
- The renderer's check confirms the rendered apps match the YAML.
