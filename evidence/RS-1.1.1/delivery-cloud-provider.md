# Delivery: the IL5 cloud provider's confirmation of the response actions

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the IL5 cloud provider would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | Microsoft, the IL5 cloud provider for Azure Government |
| Delivered | Written confirmation, through KESTREL's support agreement, of the native response actions and Defender for Cloud alert operations the cloud runbooks use (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM), Marcus Oyelaran, with the Platform Team lead |
| Unblocks | RS-1.1.1, RS-1.1.2 |

## What Was Delivered

The Security Team asked Microsoft to confirm, for KESTREL's Azure Government tenant, the actions its cloud runbooks rely on. The confirmation covers three subjects.

First, the storage, identity, and Key Vault actions. Closing a storage account to every network, regenerating its keys, revoking its user delegation keys, removing a service principal's credentials and a managed identity's federated credential, and disabling a Key Vault secret all behave in Azure Government as Microsoft Learn documents them.

Second, the alert operations. Defender for Cloud's subscription-level alert state operations, which set a finding in progress, resolved, or dismissed, are available in Azure Government.

Third, the alert types. Microsoft named the alert type prefixes each enabled Defender plan raises in Azure Government, which the binding's patterns use.

## What It Allows KESTREL to Build

- The five cloud runbooks and the action catalog (RS-1.1.1).
- The binding's state rules and runbook selection (RS-1.1.2).

## Limits and Open Terms

- Microsoft's confirmation covers the services as configured today. A Defender plan enabled later needs its alert types confirmed before the binding adds it.
- Each runbook is still exercised on the live tenant before it is relied on, under the exercise program.
