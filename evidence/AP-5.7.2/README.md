# AP-5.7.2: API Inventory Enrichment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Kendra Voss, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since Shadow/Undocumented API Discovery carries the outcome's mappings |

## What Was Done

The runtime API inventory records 17 APIs across 16 applications, built from the intake answers to the API questions rather than a second register. Each carries the schema intake recorded, its routes, and its hosts. It also records the owner from the owner-team tag, the CCSD information types from the label set, how callers authenticate, and what authorizes them.

The alert triage endpoint's authentication is recorded as unknown, with SEC-2101 to confirm it. The gateway's API register keeps only its protection settings, and a check holds the two to the same owner and schema.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runtime API inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/apis.yaml) | Real, in this repository |
| [The inventory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_apis.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_apis.py) | Real, in this repository |
| [The gateway API register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/api-protection.yaml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, the runtime API inventory | Real, in this repository |
| SEC-2101 | Notional |

## How It Was Verified

- The inventory check confirms every application whose intake shows an API has an entry with the recorded schema and the record's owner, and that partner product routes equal the OpenAPI paths.
- Its test rejects 16 broken copies, among them an owner outside the tagging framework, a type that is not a CCSD row, an unknown method with no task, and a gateway API missing from the inventory.
