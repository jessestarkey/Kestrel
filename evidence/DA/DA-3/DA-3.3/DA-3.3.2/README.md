# DA-3.3.2: Vault Service Tier Selection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-04-15, on the demo clock |
| Story | [DA-3.3](https://github.com/jessestarkey/Kestrel/issues/1034) |
| Issue | [#1036](https://github.com/jessestarkey/Kestrel/issues/1036) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-12 (partial) |

## What Was Done

KMP Section 2 records the tier selection and its rationale. Cloud keys use Key Vault Premium, one vault per spoke, because its HSM-backed keys are validated at FIPS 140-3 Level 3 inside each spoke’s own boundary. The root keys stay in the nShield HSMs, with a standby at the alternate site.

Throughput and availability are covered as well. Premium’s throughput covers KESTREL’s peak, which is training runs unwrapping data keys, and the HSMs run as a pair.

The selection is reviewed each year. The first cycle is its own board issue, [#1627](https://github.com/jessestarkey/Kestrel/issues/1627), due 2028-04-14.

## Artifacts

| Artifact | Kind |
|---|---|
| [KMP, Section 2, the vault tiers and their rationale](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#2-key-ownership-and-vault-infrastructure) | Real, in this repository |
| [Decision CCB-2027-008](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The first review cycle, [#1627](https://github.com/jessestarkey/Kestrel/issues/1627), created by [`tools/github/recurring.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| Microsoft’s FIPS 140-3 certificate for the Key Vault Premium HSMs, and the quarterly throttling report from Splunk | Notional, would exist in a live system |

## How It Was Verified

- The module builds the tier the KMP selects in every spoke, and its tests fail on any other SKU.
- The plan rules in `crypto.rego` and the Azure Policy key strength definition enforce the KMP’s algorithm baseline on the keys the tier holds.
