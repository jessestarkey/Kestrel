# DE-2.2.2: Log Storage Operations

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/1133) |
| Issue | [#1135](https://github.com/jessestarkey/Kestrel/issues/1135) |
| Performed by | Platform Team (Logging Administrators), with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Every operation on KESTREL's own log stores is now recorded where the administrators of that store cannot edit it. The Azure side was built under earlier decisions. The logging initiative gives the security workspace and the export hub their own diagnostic settings, and gives every subscription an activity log setting. The workspace's query audit lands in LAQueryLogs and leaves through the data export. The export hub's logs land in AzureDiagnostics, which Splunk queries. Retention, purge, and export changes appear in the activity log. All of it reaches Splunk, which the Azure administrators do not control.

The missing piece was Splunk's own record, which decision CCB-2027-021 left waiting on forwarding to the CSSP. Splunk records every search, export, and delete attempt in its `_audit` index, and every configuration change, retention included, in `_configtracker`. Two new apps now copy both to the CSSP's receiver, which no KESTREL administrator controls:
1. On the heavy forwarders, the copy goes to both the indexers and the CSSP.
2. On the indexers, search heads, cluster manager, and deployment server, the server keeps its own copy and forwards only those events.

Both apps use the same certificate checks, acknowledgment, and CNSA suites as every other forwarding path.

A new High detection fires on any change to a log store's retention, deletion, or export. It covers the workspace, its tables, its data export, the export hub, and diagnostic settings, along with Splunk's index settings and its delete command. The analyst matches each change to its merge request, and treats a change with none as tampering with the audit record.

Items to confirm on a live system:
- The CSSP's receiver address and the certificate it presents, under the service agreement.
- That the CSSP receives only audit and configuration change events from the indexing servers, from its first day of volume. Splunk's outputs documentation could not be read when the apps were written, so routing on servers that index locally is unverified.
- The `_configtracker` sourcetype name and its field holding the changed file.
- The AzureActivity operation names for workspace table, purge, and data export changes, from the first such change.
- Whether the export hub's runtime audit logs need a resource-specific setting, since Microsoft documents resource-specific tables for Event Hubs that the log table register does not yet use.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), `cssp_audit_copy`, and the rendered `kestrel_cssp_audit_forwarding` and `kestrel_cssp_audit_indexing` apps | Real, in this repository |
| [The log store change detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/log-storage.yaml) | Real, in this repository |
| [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and its test | Real, in this repository |
| [The logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json), with [the log routing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_log_routing.py) | Real, in this repository |
| [CMP, Section 15, Audit and Accountability Procedures](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures) | Real, in this repository |
| The CSSP's acknowledgment of the first audit events received | Notional |

## How It Was Verified

- The Splunk check now requires both indexes in the CSSP copy, a receiver outside KESTREL, certificate checks, acknowledgment, and the change detection. Its test rejects a copy kept inside KESTREL, one missing configuration changes, one without acknowledgment, and a missing detection.
- The render check confirms the committed apps match the settings, and the log routing check confirms every workspace table reaches Splunk.
