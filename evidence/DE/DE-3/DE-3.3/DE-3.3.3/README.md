# DE-3.3.3: Audit Processing Failure and Silent-Source Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-28, on the demo clock |
| Story | [DE-3.3](https://github.com/jessestarkey/Kestrel/issues/1189) |
| Issue | [#1192](https://github.com/jessestarkey/Kestrel/issues/1192) |
| Performed by | Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-5 (full), AU-5(1) (full), AU-5(2) (full) |

## What Was Done

Splunk now alerts on each way logging can fail. A host that sent records in the past week and sends none for an hour raises a Medium finding, checked every 15 minutes. A blocked indexer processing queue or a down indexer raises a High finding. A forwarder queue past half full, or an indexer partition 75 percent full, raises a Medium finding.

KESTREL decided that a full store halts nothing. An indexer stops writing at 50 GB free rather than overwriting records, and the forwarders hold new records in their disk queues until space is added. The systems being audited keep running. The decision is recorded in CMP Section 15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The audit integrity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/audit-integrity.yaml) and [the platform health detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/platform-health.yaml) | Real, in this repository |
| [The indexers' free space floor](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), rendered into [their server settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_peer/default/server.conf) | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [CMP, Section 15](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures), version 0.17 | Real, in this repository |
| [Decision CCB-2027-069](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The Splunk check confirms the free space floor and capacity warning are set, the capacity detection warns at the threshold the platform file sets, and the queue, break-glass, and silent-source detections exist.
- Its test rejects 28 broken setups, including a capacity warning that disagrees with its detection.
- The render check confirms the rendered server settings match the platform file.
