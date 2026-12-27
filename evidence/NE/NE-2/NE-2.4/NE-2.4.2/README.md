# NE-2.4.2: Spoke Cloud Network Peering

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-2.4](https://github.com/jessestarkey/Kestrel/issues/380) |
| Issue | [#382](https://github.com/jessestarkey/Kestrel/issues/382) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(3) (partial) |

## What Was Done

Each spoke peers only with the hub, and the hub builds its side of every peering. The peerings forward traffic but never offer the hub’s gateway, so spokes reach the circuits only through the firewalls.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `hub` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/hub) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/tests/hub.tftest.hcl) | Real, in this repository |
| [The spoke module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/spoke/main.tf), which peers each spoke only with the hub and routes everything to the firewalls | Real, in this repository |
| [Decision CCB-2027-011](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The hub’s apply output, after the inherited control check confirms the VM-Series offer in Azure Government | Notional, would exist in a live system |

## How It Was Verified

- The hub’s tests confirm all ten peerings forward without offering the gateway, and every circuit route to a spoke goes to the firewalls. They also confirm the pair spans two zones behind HA ports, and only the data interfaces forward. They run in the Validate infrastructure workflow.
