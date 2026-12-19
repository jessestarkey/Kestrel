# DE-2.2.7: Data Service Logging Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial), for the configuration the other data service activities define |

## What Was Done

Data service logging is deployed as code at creation. The resource logging initiative's deploy-if-not-exists definitions give a new data service its diagnostic setting the moment it exists, and remediation tasks bring older resources into line. Module-built services, such as the PostgreSQL servers, set their diagnostic settings in the module itself.

The data service check runs in the Validate infrastructure workflow on every pull request. It fails a change that adds a data resource of a barred type, of a type outside every class, or of a module-only type without a diagnostic setting in the same file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json) | Real, in this repository |
| [The data service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_data_services.py) and its test | Real, in this repository |
| Remediation task results for each subscription | Notional, would exist in a live system |

## How It Was Verified

- The data service check scans every OpenTofu root and confirms each data resource is classed and logged. Its test rejects a barred type, an unclassed type, and a module that sets no diagnostic setting.
- The policy check confirms the 72 definitions and their initiatives are consistent.
