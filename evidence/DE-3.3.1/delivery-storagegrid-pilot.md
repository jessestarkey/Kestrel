# Delivery: StorageGRID log bucket and the Object Lock pilot result

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real installation and pilot would plausibly produce, on the demo clock.

| Field | Value |
|---|---|
| Party | NetApp, the StorageGRID supplier under contract C16, with KESTREL's Logging Administrators |
| Delivered | The installed grid with S3 Object Lock enabled, the security log bucket, and the pilot's result (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (Logging Administrators), with the Platform Team |
| Unblocks | DE-3.3.1, DE-3.2.2 |

## What Was Delivered

NetApp's installation engineers built the grid at the data center under the storage baselines in `infra/storage/baselines.yaml`, with S3 Object Lock enabled for the grid. This record covers only the security log bucket, `kestrel-security-logs`. The data lake zones and the backup copies are recorded by their own activities.

The log bucket was created with S3 Object Lock and a default retention of 913 days in compliance mode. Its tenant grants the indexers' S3 identity write access and no delete. The Logging Administrators then ran the pilot that `infra/splunk/platform.yaml` had held open. It had three results:

1. Ingest actions on the indexers accepted the grid's HTTPS endpoint, its certificate from KESTREL's PKI, and signature version 4.
2. Every upload carried the integrity checksum Object Lock requires, and the grid stored each object under the bucket's default retention.
3. A delete and a retention shortening, attempted with the grid's root account, were both refused.

The pilot also read a day of objects back into a temporary restore index, and found every event with its time, host, source, and sourcetype intact.

## What It Allows KESTREL to Build

- The object-locked copy moves from pilot to configured, and the Splunk check now requires it to be configured (DE-3.3.1).
- The same copy serves as the archive tier, held 30 months (DE-3.2.2).

## Limits and Open Terms

- The grid has one site. Its copy at the alternate site is not yet built, so a loss of the data center would leave the archive with the CSSP's 12-month copy until the grid is restored.
- The clone ruleset was built through the ingest actions page on the cluster manager, so its exact settings are held there and in the pilot record rather than rendered from YAML.
- StorageGRID's audit of the bucket reaches Splunk once the object store source is connected.
