# DI-3.3.1: Cloud Storage Secure Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-3.3](https://github.com/jessestarkey/Kestrel/issues/232) |
| Issue | [#233](https://github.com/jessestarkey/Kestrel/issues/233) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

The storage platform baseline from DI-3.4.1 already denied public network access and set logging. Two gaps remained, and two new definitions close them, each mirroring a Microsoft built-in by GUID. One denies anonymous blob access, and the other denies cross-tenant object replication. Both join the IL5 secure configuration initiative, so every spoke inherits them.

A storage and database baseline register now extends the platform baselines with the rules Azure Policy cannot see. Its check confirms that every storage account the platform baseline covers is reached only through a private endpoint in its own spoke, with no connection out of it. It also confirms the access logs reach Splunk through the security export.

Item to confirm on a live system: that both built-ins and their aliases are available in Azure Government.

## Artifacts

| Artifact | Kind |
|---|---|
| [The storage and database baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/check.py) and its test | Real, in this repository |
| The two new definitions, [anonymous blob access](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-storage-blob-anonymous-access-disabled.json) and [cross-tenant replication](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-storage-cross-tenant-replication-disabled.json) | Real, in this repository |
| [CMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks), Storage and databases | Real, in this repository |

## How It Was Verified

The policy definition check, the platform baseline check, and the storage check pass, and the storage test rejects 12 broken copies. The built-ins' GUIDs, effects, and aliases were read from the Azure/azure-policy repository's built-in definitions.
