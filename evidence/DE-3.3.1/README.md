# DE-3.3.1: Write-Once/Immutable Log Storage Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.3](https://github.com/jessestarkey/Kestrel/issues/1189) |
| Issue | [#1190](https://github.com/jessestarkey/Kestrel/issues/1190) |
| Performed by | Security Team (Logging Administrators), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-9 (partial), AU-9(2) (full), AU-9(3) (partial) |

## What Was Done

The centralized log store now holds every record under a lock no account can lift, and binds each record so alteration is detectable. The work has two parts.

First, cryptographic binding. Every index hashes each 128 KB slice of its records with SHA-256 as it writes them, and hashes the slice hashes when a bucket rolls, as the Splunk STIG requires. A later change to any record shows when the integrity check runs. That was in place from the batch that built the platform.

Second, the lock. Ingest actions on the indexers clone every record, as it arrives, to the `kestrel-security-logs` bucket in StorageGRID. The bucket holds each object 913 days under S3 Object Lock in compliance mode, which no account can shorten, the grid's root included. The copy sits on storage separate from every system it audits. It had been held as a pilot until the grid was built and the pilot confirmed Splunk's uploads meet Object Lock's checksum requirement. [The pilot record](delivery-storagegrid-pilot.md) shows the grid built, the uploads accepted, and a delete and a retention shortening by the root account refused. The renderer now writes the remote file system destination, and the Splunk check requires the copy to be configured.

Items to confirm on a live system:
- The clone ruleset's settings, which the ingest actions page on the cluster manager writes, since Splunk's ingest actions documentation could not be read when the app was rendered.
- The bucket's default retention and the tenant's write-only grant, on the grid, since NetApp's documentation site refused automated reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), `integrity` and `immutable_copy`, with the rendered `kestrel_archive` and `kestrel_indexes` apps | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and its test | Real, in this repository |
| [CMP, Section 15](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures) | Real, in this repository |
| [The StorageGRID pilot record](delivery-storagegrid-pilot.md) | Notional |
| The pilot's upload and refused-delete results from the grid's audit | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check requires every index to hash its records, and the copy to be configured under a compliance-mode lock held at least 913 days.
- Its test rejects an object lock in governance mode, one shorter than retention, a copy still a pilot, and indexes that do not hash their records.
- Splunk's outputs.conf reference for 9.4 was read for the destination's path, endpoint, and signature version settings.
