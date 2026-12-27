# DI-3.3.3 August 2030 Record: The StorageGRID Audit Log Reaching Splunk

> **Notional system.** KESTREL is fictional. This record shows what a record of a newly connected audit source holds. The events and counts are notional.

| Field | Value |
|---|---|
| Answers | ASR-2030-03-F02, due 2030-08-31 |
| Performed | 2030-08-12 to 2030-08-20, on the demo clock |
| Performed by | The Logging Administrators, with Owen Pritchard, Platform Team lead |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [Configuration Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), and the object store source in [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) |

## What Changed

The grid at the data center has run since 2028-05-19 and holds the security log archive and the data lake zones. Its audit source still read as waiting, so no access to either reached Splunk.

| Date | Step |
|---|---|
| 2030-08-12 | The heavy forwarders took a TLS listener on 6520 for the object store source, accepting only the out-of-band network |
| 2030-08-12 | The rule base's syslog service and the forwarders' host firewall widened to 6514 to 6520, under CCB-2027-211 of the same day |
| 2030-08-13 | The Platform Team set the admin node's external syslog server to the forwarders over TLS, for audit messages at the normal level |
| 2030-08-20 | The Logging Administrators confirmed the events in the storage index and reviewed a sample |

The host firewall change also corrected an older gap in the forwarders. The forwarders' host firewall had opened only 6514, while five other listeners used 6515 to 6519.

## The Events in Splunk

From 2030-08-13 to 2030-08-19 the storage index received the grid's audit messages from every storage node, through the admin node.

| Sample | Result |
|---|---|
| Writes to the log archive bucket by the archive identity | Present, one stream for each indexer bucket roll |
| A delete attempt on the log archive bucket by a test identity | Refused by Object Lock and recorded |
| Reads of each data lake zone by its pipeline identity | Present, one for each zone |
| Changes to a grid configuration from the Grid Manager | Present, with the administrator's name |

## What Remains

The alternate site's grid is not built, so it takes its own source entry and trigger when it is. On 2030-08-27 the board recorded the data center grid as built under CCB-2027-214. The CCB-2027-133 condition closed on this sample, and the CCB-2027-109 condition on the log bucket is due 2030-09-30. The alternate grid has its own condition, due within 30 days of that grid being built.

## Result

The grid's audit now reaches Splunk, and a dated sample shows it. The source reads configured in `sources.yaml`, so `infra/splunk/check.py` no longer counts it as waiting.
