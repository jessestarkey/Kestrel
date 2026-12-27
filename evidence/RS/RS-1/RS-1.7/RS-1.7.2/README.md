# RS-1.7.2: Telemetry and Sensor Delivery to the Provider

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [RS-1.7](https://github.com/jessestarkey/Kestrel/issues/1225) |
| Issue | [#1227](https://github.com/jessestarkey/Kestrel/issues/1227) |
| Performed by | Security Team (Logging Administrators) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-7 (full) |

## What Was Done

Every index now reaches the CSSP, not only Splunk's own audit trail. A new app on the indexers indexes what each receives and forwards a copy to the CSSP's receiver, named in the service agreement's annex. Forwarding from the indexers means one path carries cloud and on-premises records alike, after parsing. It uses the same TLS 1.2 suites, certificate checks, and acknowledgment as every other forwarding path. The audit trail copy keeps its own output group, so those events are not sent twice.

A stopped feed raises no error at the CSSP, which only sees nothing arrive. A new High detection therefore sums what each indexer sent the CSSP every 15 minutes, and lists every indexer, so one that sent nothing still appears. The Logging Administrators restore the feed, since only they administer Splunk. The IRP said the Platform Team restored it, which DE-3.3.2's duty separation no longer allows, and Section 8 is corrected.

The rule base already carries the feed from the security monitoring segment to the CSSP's published addresses on F11.

Items to confirm on a live system:
- That Splunk's metrics log names the output group's connections as `kestrel_cssp_telemetry:<address>:<port>` in its tcpout connections group, as the detection's search assumes.
- The CSSP's receiver address and the certificate it presents.
- The feed's volume across DISN at full load, about 480 GB a day of planned ingest.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), `cssp_telemetry`, and the rendered `kestrel_cssp_telemetry` app | Real, in this repository |
| [The feed stall detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cssp-feed.yaml) | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and its test | Real, in this repository |
| [IRP, Section 8](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#8-cyber-defense-service-provider-coordination) | Real, in this repository |
| The CSSP's confirmation of the first day received | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check requires every index to go from the indexers to a receiver outside KESTREL, with certificate checks and acknowledgment, and a stall detection naming every indexer.
- Its test rejects a feed kept inside KESTREL, one limited to some indexes, one without acknowledgment, and a stall detection missing an indexer.
- The CSSP check confirms the agreement's receiver, scope, and stall alert match the feed.
- The render check confirms the committed apps match the settings.
