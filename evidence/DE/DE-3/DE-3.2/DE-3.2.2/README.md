# DE-3.2.2: Long-Term/Archive Retention Policy Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.2](https://github.com/jessestarkey/Kestrel/issues/1184) |
| Issue | [#1186](https://github.com/jessestarkey/Kestrel/issues/1186) |
| Performed by | Security Team (Logging Administrators) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-11 (full), AU-11(1) (full) |

## What Was Done

The archive tier is now enforced by storage that no account can shorten. Rather than roll frozen buckets to a second store, KESTREL uses the object-locked copy built under Write-Once/Immutable Log Storage Configuration as the archive. Ingest actions write every record to StorageGRID as it arrives, and the bucket holds each object 913 days, 30 months, in compliance mode. Splunk freezes each bucket at 365 days and deletes it, since the archive already holds it.

On one hand, rolling frozen buckets would keep Splunk's own format and its integrity hashes. On the other hand, it would need a script, a second bucket, and a filesystem path StorageGRID does not offer, and a bucket lost before it froze would never reach the archive. The copy written on arrival has neither gap, so KESTREL chose it.

The archive is written as compressed, line-delimited JSON, partitioned by day and sourcetype, so a restore can find a window and read it back. The pilot read a day back into a temporary restore index and found every event's time, host, source, and sourcetype intact. Each period and its basis are in CMP Section 13. The source-specific periods other outcomes set act as floors under it.

Having said that, a restore counts against the ingest license, so each one is limited to the window it needs. The annual restore test, which reads back an archived sample and records the time taken, proves the archive stays readable.

Items to confirm on a live system:
- The license cost of the first annual restore test, against the license's headroom.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), `immutable_copy` and `retention`, with the rendered `kestrel_archive` and `kestrel_indexes` apps | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and its test | Real, in this repository |
| [CMP, Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [The StorageGRID pilot record](../../DE-3.3/DE-3.3.1/delivery-storagegrid-pilot.md) | Notional |

## How It Was Verified

- The Splunk check requires every index to freeze at 365 days, and the archive to be configured, held at least 913 days, and written as line-delimited JSON partitioned by date.
- Its test rejects logs searchable for six months, an archive still a pilot, and an archive written as raw events.
- Splunk's outputs.conf reference for 9.4 was read for the remote file system destination's settings and their allowed values.
