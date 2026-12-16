# DA-2.3.3: File Transfer Audit Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DA-2.3](https://github.com/jessestarkey/Kestrel/issues/1013) |
| Issue | [#1016](https://github.com/jessestarkey/Kestrel/issues/1016) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Every path in the transfer register now names the Splunk sources that record its transfers. It also says where each of six fields comes from: the initiating identity, source, destination, file, size, and result. The destination is required on every path, since most services leave it out and an exfiltration investigation needs it. A Phase 3 path may record what will log it instead, but no Phase 1 path may.

SFTP sessions had no record of which files they moved. The SSH hardening role now runs the SFTP subsystem in-process, logging each open, read, write, and close with the file and its byte counts to the secure log. The universal forwarders already send that log to Splunk through the `hosts` source. Blob storage, StorageGRID, Artifactory, Veeam, the vaults, and Confluence already reached Splunk through existing sources, so no new source was needed.

Two Splunk detections now watch for bulk reads, each raising a medium finding. The first fires when one SFTP session reads more than 1 GB from a KESTREL host in an hour. The second fires when one identity reads more than 50 GB from a storage account in an hour. Data Loss Prevention and Monitoring reads the same records from Phase 2, rather than building a second detection stack.

The retention the DMP sets for security telemetry, row 14, applies through the existing index retention in CMP Section 13.

Items to confirm on a live system:
- That internal-sftp's records in `/var/log/secure` carry the syslog tag and close format the SFTP detection's extraction expects.
- That StorageBlobLogs reach the azure index through the Event Hub export with `Type`, `RequesterUpn`, and `ResponseBodySize` as the blob detection reads them.
- That StorageGRID's audit messages record the client address and object size for each S3 request, once StorageGRID is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The transfer register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/paths.yaml), with its required fields and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check.py) | Real, in this repository |
| [The file transfer detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/file-transfer.yaml), rendered into the detections app | Real, in this repository |
| [The SSH hardening role's SFTP logging](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/remote_access_hardening/defaults/main.yml) | Real, in this repository |
| The first SFTP transfer record from a data center host in Splunk | Notional |

## How It Was Verified

The transfer check fails a path whose log source is missing from Splunk's source register or whose fields leave out the destination, and its test proves both. The Splunk check accepts the two detections' severity, security domain, schedule, suppression, and drilldown, and the rendered apps match the YAML.
