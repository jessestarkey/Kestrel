# DE-2.2.1: Resource Level Data Plane Logs

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/1133) |
| Issue | [#1134](https://github.com/jessestarkey/Kestrel/issues/1134) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every storage account's blob, file, queue, and table services, every AI services account, search service, and ML workspace, and every Service Bus namespace get a diagnostic setting that sends every log to the security workspace. Reads, writes, deletes, and lists are recorded, not only management operations.

The definitions are copied from Microsoft's built-in definitions and deploy the setting wherever it is missing. Remediation tasks bring resources from before the initiative into line. StorageGRID's audit logs will cover the data lake zones when it is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json), assigned by the [management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/main.tf) | Real, in this repository |
| The storage definitions, such as [`kestrel-log-storage-blob`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-storage-blob.json), and [`kestrel-log-ai-services`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-ai-services.json), [`kestrel-log-search`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-search.json), and [`kestrel-log-ml-workspace`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-ml-workspace.json) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each definition's compliance state, and the remediation tasks' results | Notional, would exist in a live system |

## How It Was Verified

- The policy check confirms every definition is consistent, and the coverage check confirms each managed service holding data is covered. They run in the Validate infrastructure workflow.
