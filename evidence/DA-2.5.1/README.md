# DA-2.5.1: Customer-Managed-Key Adoption Decision and Requirements Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DA-2.5](https://github.com/jessestarkey/Kestrel/issues/1021) |
| Issue | [#1022](https://github.com/jessestarkey/Kestrel/issues/1022) |
| Performed by | Platform Team (Tier 0 administrators), with the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-12 (partial) |

## What Was Done

KMP Section 2 already said which data takes customer-managed keys, but not what that choice requires. It now gives each key ownership tier four requirements: availability, rotation, recovery, and separation of duties. The customer-managed tier keeps the same key in each spoke's vault and its recovery vault, rotates within 365 days with 30 days' notice, and survives deletion for 90 days under purge protection. Its administration is separated as KMP Section 5 sets out. The HSM-only and backup-escrowed tiers state theirs, and the platform-managed tier records that the provider holds all four.

The decision stands as the KMP set it at version 0.7. Every store holding data takes a customer-managed key, dev/test included, even though the SADD would allow platform keys for synthetic data outside ML Dev/Test. A second key regime for dev/test would cost more to run than it saves.

Before writing the requirement, the Platform Team listed every service where a customer-managed key is unavailable, costly, or unnecessary, so the requirement creates no standing exception. There are seven. The security workspace stays an open decision for the board. Application Gateway, API Management, and the vaults need no key. Entra ID and Defender for Cloud are inherited from the provider. Azure OpenAI's abuse monitoring store is closed by Microsoft's approval under DI-3.4.1. The Phase 3 feedback queues are designed on Service Bus Premium, the tier that takes a customer-managed key.

The requirements live in the ownership file, and a check holds them to what KESTREL builds. The customer-managed tier's rotation and source must match the key register, and its recovery must match the vault module's purge protection and soft delete. The backup tier's rotation must match the backup keys, and each tier's separation must name a service in the separation register. Every exemption in the key register must be a recorded limit. Its test proves that 13 broken copies of the mapping are rejected.

Items to confirm on a live system:
- That Service Bus offers a customer-managed key only on Premium, before the feedback endpoints are designed.
- That each Machine Learning workspace's container registry is created on Premium under ML Dev/Test's data key.

## Artifacts

| Artifact | Kind |
|---|---|
| [The key ownership file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/ownership.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check_ownership.py) and its test | Real, in this repository |
| [The KMP](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2, version NEXT | Real, in this repository |
| The board's yearly review of the decision | Notional |

## How It Was Verified

The check reads the key register, the vault module, the backup security file, the separation register, and the KMP directly. A change to any of them that contradicts a tier's requirements fails the Validate infrastructure workflow.
