# DA-3.12.1: Secrets Vault Deletion Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.12](https://github.com/jessestarkey/Kestrel/issues/1065) |
| Issue | [#1066](https://github.com/jessestarkey/Kestrel/issues/1066) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the SADD maps no control to this outcome |

## What Was Done

Every vault the key-vault module builds already had purge protection and 90-day soft delete. The Azure Policy definition denied a vault without purge protection, but allowed a shorter retention. It now also denies a vault whose retention is under 90 days, since retention cannot change after a vault is created.

KMP Section 2 now sets out recovery. A Tier 0 administrator recovers a key, secret, or certificate with the key administrator role, after PIM approval. A whole vault is recovered by re-applying its spoke's OpenTofu root. Microsoft's documentation says a recovered vault does not regain its role assignments, and the apply recreates them and the diagnostic setting. Splunk raises a high finding on any deletion and a critical one on any purge attempt, so a deletion is found while it can be undone.

Items to confirm on a live system:
- That Azure Policy evaluates the `softDeleteRetentionInDays` alias on a new vault.
- A vault recovery on a dev/test spoke by re-applying its root, with its role assignments checked afterward.

## Artifacts

| Artifact | Kind |
|---|---|
| [The purge protection policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-keyvault-purge-protection.json), version 1.1.0 | Real, in this repository |
| [The vault detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vault-threat.yaml) | Real, in this repository |
| [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2 | Real, in this repository |
| The dev/test vault recovery record | Notional |
