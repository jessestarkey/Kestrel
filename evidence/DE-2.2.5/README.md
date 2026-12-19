# DE-2.2.5: NoSQL Operations Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

KESTREL runs no managed NoSQL store today, so this activity makes sure one is logged from the moment it exists. A new policy definition gives every Cosmos DB account a diagnostic setting to the security workspace, in resource-specific tables.

The setting turns on every operation category, covering data-plane requests for each API (NoSQL, MongoDB, Cassandra, Gremlin, and Table) and control-plane requests. A NoSQL engine logs requests rather than statement text, so the records name the operation, the collection, the caller, and the result. The definition joins the resource logging initiative, and the export path sends the new tables to the azure index.

The data service register places Cosmos DB and the table service in the NoSQL class. It also records Splunk's own KV store as an on-premises NoSQL instance, whose reads and writes Splunk's own audit index already records. The check fails if a NoSQL type stops logging any operation category.

Items to confirm on a live system:
- The Cosmos DB category names and their resource-specific tables, such as CDBDataPlaneRequests and CDBMongoRequests, in Azure Government, owned by the Platform Team, at the first Cosmos DB account.
- That the security workspace's data export accepts each CDB table, owned by the Platform Team, at the first Cosmos DB account.
- That Splunk's _audit index records KV store collection reads and writes by the calling app and user, owned by the Security Team, at the next Splunk upgrade review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Cosmos DB logging definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-cosmosdb.json) in [the resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json) | Real, in this repository |
| [The table map](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/log-tables.yaml) and [the export list](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/kestrel.auto.tfvars) | Real, in this repository |
| [The data service register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/data-services.yaml) and [The data service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_data_services.py) and its test | Real, in this repository |
| Cosmos DB request records in the azure index | Notional, would exist in a live system |

## How It Was Verified

- The data service check confirms every NoSQL type has its definition in the initiative, a table mapping, and every operation category on. Its test rejects a NoSQL definition that drops the Mongo category.
- The log routing check confirms every new table is exported to Splunk, and the policy check confirms the definition and its initiative agree.
