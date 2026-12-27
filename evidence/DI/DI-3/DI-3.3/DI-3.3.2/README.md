# DI-3.3.2: Cloud Database Secure Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-3.3](https://github.com/jessestarkey/Kestrel/issues/232) |
| Issue | [#234](https://github.com/jessestarkey/Kestrel/issues/234) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

The database baselines now cover authentication and audit as well as network exposure. A new definition requires Entra-only authentication on Azure SQL, replacing a promise to set it when the portal database is built. Four definitions report a PostgreSQL flexible server that does not log connections, disconnections, or checkpoints, or does not run pgaudit. Each mirrors a Microsoft built-in by GUID.

The PostgreSQL root now sets those parameters on every server. pgaudit is allow-listed, loaded at start, and records DDL and role changes, which only the engine sees. Its OpenTofu tests check each value on both servers. The register's check confirms each database service is reached only at a private endpoint in its own spoke.

Items to confirm on a live system:
- That setting shared_preload_libraries to pg_stat_statements and pgaudit keeps every library the server needs.
- That log_disconnections is settable on the flexible server, as the built-in implies.
- That each built-in is available in Azure Government.

## Artifacts

| Artifact | Kind |
|---|---|
| [The storage and database baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/check.py) and its test | Real, in this repository |
| [The PostgreSQL root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/databases/main.tf), with its tests | Real, in this repository |
| Five new definitions in [infra/policy/azure/definitions](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/azure/definitions), in the IL5 secure configuration initiative | Real, in this repository |

## How It Was Verified

The policy checks and OpenTofu tests pass. The built-ins were read from the Azure/azure-policy repository, and the pgaudit steps from Microsoft Learn's audit logging and extension pages.
