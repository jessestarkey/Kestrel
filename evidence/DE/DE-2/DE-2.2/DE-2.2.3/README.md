# DE-2.2.3: Database Activity Auditing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/1133) |
| Issue | [#1136](https://github.com/jessestarkey/Kestrel/issues/1136) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every SQL server has auditing turned on to the security workspace, and every SQL database's diagnostic setting sends its audit events there. MySQL flexible servers, which hold STIG Manager's data, send their logs the same way.

Self-hosted database engines on premises take native audit through their STIG roles when they are built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json), assigned by the [management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/main.tf) | Real, in this repository |
| [`kestrel-log-sql-auditing`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-sql-auditing.json), [`kestrel-log-sql-database`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-sql-database.json), and [`kestrel-log-mysql`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-mysql.json) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [The management group's tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each definition's compliance state, and the remediation tasks' results | Notional, would exist in a live system |

## How It Was Verified

- The coverage check confirms the portal database is covered by both the auditing and the logging definitions, and its test rejects an initiative without SQL auditing.
- The management group's tests confirm the assignment holds the SQL Security Manager role its auditing definition needs. They run in the Validate infrastructure workflow.
