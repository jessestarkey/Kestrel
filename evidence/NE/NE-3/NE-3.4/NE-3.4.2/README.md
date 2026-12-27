# NE-3.4.2: Managed Private DNS for Private Endpoints

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [NE-3.4](https://github.com/jessestarkey/Kestrel/issues/455) |
| Issue | [#457](https://github.com/jessestarkey/Kestrel/issues/457) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-20(2) (partial) |

## What Was Done

Each managed service KESTREL uses has its private endpoint zone, named as Microsoft publishes it for Azure Government. Azure OpenAI resolves through the cognitive services zone, since Azure Government lists no separate OpenAI zone.

Each private endpoint registers in its zone through a DNS zone group, as the spoke Key Vaults already do, so a service resolves to its endpoint’s private address.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `private-dns` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/private-dns), [its zone list](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/kestrel.auto.tfvars), and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/tests/private_dns.tftest.hcl) | Real, in this repository |
| Microsoft’s published private DNS zone values for Azure Government, the source of the zone list | Real, in this repository |
| [The Key Vault module’s private endpoint and zone group](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/key-vault/main.tf) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The tests confirm that the vault zone exists and that a public zone is rejected from the private endpoint list. The checks and tests run in the Validate infrastructure workflow.
- Every zone name was checked against Microsoft’s published Government values before it was added.
