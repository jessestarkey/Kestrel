# DE-3.4.4: Timestamp Format Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [DE-3.4](https://github.com/jessestarkey/Kestrel/issues/1193) |
| Issue | [#1197](https://github.com/jessestarkey/Kestrel/issues/1197) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-138](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-8 (full) |

## What Was Done

Every one of KESTREL's 34 source classes now has a recorded timestamp format in the timestamp register. Each source is utc, offset, or normalized, and local time with no offset is never accepted. A normalized source writes time with no zone, such as rsyslog's default file format, a firewall's syslog, or the HSM audit log. Its device clock is set to UTC, and Splunk reads its sourcetypes as UTC at ingest through a TZ setting render.py writes. Ten sources are normalized this way. The time_sync role now also sets every RHEL host's zone to UTC.

KESTREL requires sub-second timestamps. Eighteen sources record only whole seconds, and the register flags each with the reason it is accepted, such as a scheduled job that writes one result per run. KESTREL's own job formats end in a literal Z, so render.py now reads them as UTC rather than in the indexer's zone.

The work found a gap in the Splunk deployment. The indexers parse what the universal forwarders send, but they did not take kestrel_parsing, so KESTREL's own timestamp settings applied only to records arriving through the heavy forwarders. The deployment playbook now stages kestrel_parsing to the peers as well. A new detection raises a finding whenever Splunk logs that it could not parse a source's timestamp.

Items to confirm on a live system:
- The register marks these timestamp formats for confirmation: the APIC, the management controllers, the privileged access vault, the HSM audit log, GitLab's events, and PAN-OS high-resolution timestamps. The transfer gateway and the ground segment join them when they arrive.
- The parser warning's context format, which the parse detection reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The timestamp register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/timestamps.yaml) | Real, in this repository |
| [The rendered parsing settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_parsing/default/props.conf), written by [render.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| [The parse detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/time.yaml) | Real, in this repository |
| [The deployment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/deploy-splunk.yml) and [the time_sync role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/time_sync/tasks/linux.yml) | Real, in this repository |
| [The timestamp check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_timestamps.py) and [its test of broken copies](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_timestamps.py) | Real, in this repository |
| [CMP, Section 15, Audit and Accountability Procedures](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures) | Real, in this repository |

## How It Was Verified

- The check confirms every source has an entry, each is utc, offset, or normalized, each normalized sourcetype is read as UTC, and each whole-second source is flagged. It confirms KESTREL's own formats agree with their entries, the indexers take kestrel_parsing, and the parse detection exists.
- Its test rejects a missing or unknown source, local time, and a normalized source nobody sets to UTC or not read as UTC. It also rejects an unflagged whole-second source, a literal Z not read as UTC, and an offset source with no offset. The last cases are a whole-second format called sub-second, and indexers without the parsing.
