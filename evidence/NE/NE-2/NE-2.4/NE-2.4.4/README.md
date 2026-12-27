# NE-2.4.4: Cloud-Native Firewall Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-2.4](https://github.com/jessestarkey/Kestrel/issues/380) |
| Issue | [#384](https://github.com/jessestarkey/Kestrel/issues/384) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(3) (partial) |

## What Was Done

The VM-Series pair runs in two availability zones behind an internal load balancer with HA ports, on an isolated VM size. The firewalls allow no password sign-in, encrypt at the host, have no public IP address, and register with Panorama at bootstrap.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `hub` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/hub) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/tests/hub.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The hub’s apply output, after the inherited control check confirms the VM-Series offer in Azure Government | Notional, would exist in a live system |

## How It Was Verified

- The hub’s tests confirm all ten peerings forward without offering the gateway, and every circuit route to a spoke goes to the firewalls. They also confirm the pair spans two zones behind HA ports, and only the data interfaces forward. They run in the Validate infrastructure workflow.
- The VM-Series Marketplace identifiers were checked against Palo Alto Networks’ documentation. The Configuration Control Board made the build conditional on the inherited control check confirming the offer in Azure Government.
