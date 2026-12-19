# DE-2.2.6: Other Data Services Coverage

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

The data service register sorts every data service KESTREL may run into nine classes. They are relational, NoSQL, object, file, secrets, queue and stream, search and index, model and analytics, and the log platform itself. Each type names the definition or module that logs it and its table.

Each managed instance in the service integration register maps to one class entry, and each on-premises store names its audit stream and the path it reaches Splunk by. StorageGRID waits on the data lake build, and the register says so. Services KESTREL chose not to adopt, such as Synapse and Data Explorer, are listed so a later adoption is a visible change.

Azure Cache for Redis has no data-plane audit stream. The register records it, and CMP Section 13 records it as a service with no audit stream, with its compensating control. That control is Entra ID authentication with access keys disabled, so each connection names its identity, and the calling application's own data access events.

Each quarter the Platform Team enumerates every data resource in the subscriptions with Azure Resource Graph and runs the check against that export. Any data type outside a class fails the check until the register is updated.

Items to confirm on a live system:
- That Azure Resource Graph's export lists every data service resource type the register classes, owned by the Platform Team, at the first quarterly enumeration.

## Artifacts

| Artifact | Kind |
|---|---|
| [The data service register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/data-services.yaml) | Real, in this repository |
| [The data service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_data_services.py) and its test, run against the discovery export | Real, in this repository |
| [CMP Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), its data service classes paragraph | Real, in this repository |
| The quarterly Resource Graph export and its check result | Notional, would exist in a live system |

## How It Was Verified

- The data service check confirms 9 classes, 17 types each logged by policy-as-code or a module, 12 managed services classed, and 3 discovered data resources classed.
- Its test rejects an unclassed discovered Redis cache, an instance missing from the service integration register, an on-premises store with no audit path, and a CMP without the no-audit-stream record.
