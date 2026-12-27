# NE-3.4.1: Managed Private DNS for Private Resolution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [NE-3.4](https://github.com/jessestarkey/Kestrel/issues/455) |
| Issue | [#456](https://github.com/jessestarkey/Kestrel/issues/456) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-20(2) (partial) |

## What Was Done

Each spoke’s internal names sit in a private zone of their own under `az.kestrel.mil`, which is never delegated publicly. Every zone links only to Platform Prod’s virtual network, where the Infoblox resolvers sit, so spokes resolve through the resolvers rather than directly.

Automatic registration is off on every link, so only code adds records. The cloud and data center resolvers forward each other’s names across the circuit.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `private-dns` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/private-dns), [its zone list](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/kestrel.auto.tfvars), and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/tests/private_dns.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The Infoblox conditional forwarders between the cloud and data center resolvers, and the apply output | Notional, would exist in a live system |

## How It Was Verified

- The tests confirm that every zone links only to the resolvers’ network with registration off, and that every spoke has its zone. The checks and tests run in the Validate infrastructure workflow.
