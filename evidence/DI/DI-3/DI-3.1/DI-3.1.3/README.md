# DI-3.1.3: Cloud Landing Zones

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DI-3.1](https://github.com/jessestarkey/Kestrel/issues/220) |
| Issue | [#223](https://github.com/jessestarkey/Kestrel/issues/223) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, for the rule base and the guardrails |
| Controls supported | CM-2 (partial) |

## What Was Done

The landing zone is defined as OpenTofu. A management root defines KESTREL's Azure Policy definitions at its management group and assigns two initiatives there, so every spoke subscription inherits them. A spoke root then builds each spoke in its own subscription, with values for all ten spokes kept in the repository.

Each spoke peers only with the cloud hub, routes all traffic through the hub firewall, and denies inbound traffic unless a mapped flow allows it. The guardrails restrict regions, require the inventory tags, and deny public IP addresses, public data endpoints, key authentication on AI services, and vaults without purge protection. Tags audit in Phase 1 and deny from Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The landing zone, `infra/landing-zone`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone) | Real, in this repository |
| [The policy definitions and initiatives, `infra/policy/azure`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure) | Real, in this repository |
| [The ten spokes' values, `infra/landing-zone/spokes`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spokes) | Real, in this repository |
| [Decision CCB-2027-001](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Apply output from Azure Government, and a compliance export showing both initiatives assigned at the management group | Notional, would exist in a live system |

## How It Was Verified

- Both roots pass `tofu validate`, and the policy definitions pass their consistency check.
- The plan rules pass their tests, including denial of a public IP address and of an untagged resource group.
