# ID-3.1.4: Native/Local Credential Elimination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

The governance register accounts for every kind of stored credential a cloud service can carry. Local authentication is off on the security workspace and the Event Hubs export, and shared keys are off on every storage account.

A new Azure Policy definition in the IL5 initiative denies a storage account with shared key access. Existing policy already denies local keys on the AI, search, messaging, registry, and SQL services.

Two database passwords stay vaulted, because the JDBC drivers cannot refresh an Entra token. The register records why each remains.

Items to confirm on a live system:
- The storage shared key policy evaluates allowSharedKeyAccess as the definition reads it, owned by the Platform Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity governance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/npe-governance.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_npe_governance.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_npe_governance.py) | Real, in this repository |
| [The storage shared key policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-storage-shared-key-disabled.json) and [the IL5 initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json) | Real, in this repository |
| [The platform baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/platform-baselines.yaml) | Real, in this repository |
| The policy's compliance results in each subscription | Notional, would exist in a live system |

## How It Was Verified

- The governance check confirms every storage account in the landing zone turns shared keys off. The policy check and the platform baseline check pass with the new definition.
