# Delivery: IL5 cloud provider support for spill sanitization

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the IL5 cloud provider would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | Microsoft, the IL5 cloud provider, under its provisional authorization |
| Delivered | The provider's spill support procedure for Azure Government and the Microsoft 365 DoD tenant, and its confirmation of how key purge behaves (notional) |
| Delivery date | DATE-PENDING |
| Received by | Platform Team |
| Unblocks | RS-3.5.3 |

## What Was Delivered

The provider delivered two things. First, its procedure for supporting a customer's spill response, including how a support case is opened without restating the spilled content. Second, its confirmation that a purged Key Vault key cannot be recovered. Its public documentation states that a purge is permanent, and that purge protection holds a deleted key for the vault's retention period, between 7 and 90 days, before a purge is allowed (Microsoft Learn, Azure Key Vault soft-delete overview).

## What It Allows KESTREL to Build

- The cryptographic erase method for cloud copies in `infra/response/spillage.yaml` (RS-3.5.3).
- The suspension and search steps for mailboxes and chats in the collaboration copy class.

## Limits and Open Terms

- Purge protection delays a purge by the vault's retention period. Until then the key is disabled, which blocks every read of the data it protects, and the copy stays held.
- The provider's own replicas and backups of customer data fall under its authorization, and the ISSM records the provider's confirmation on the incident record.
