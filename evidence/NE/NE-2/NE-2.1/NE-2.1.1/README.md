# NE-2.1.1: Private Network Endpoint Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [NE-2.1](https://github.com/jessestarkey/Kestrel/issues/365) |
| Issue | [#366](https://github.com/jessestarkey/Kestrel/issues/366) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(4) (partial) |

## What Was Done

Every provider-managed service is reached through a private endpoint in its own spoke, registered in its private endpoint zone. The spoke Key Vaults are the first, built by their module, and later services follow the same pattern as their stories arrive.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Key Vault module’s private endpoint](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/key-vault/main.tf) | Real, in this repository |
| [The `private-dns` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/private-dns), [its zone list](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/kestrel.auto.tfvars), and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/tests/private_dns.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The Key Vault module’s tests confirm its private endpoint connects to the vault, and the private DNS tests confirm the zones exist. The checks and tests run in the Validate infrastructure workflow.
