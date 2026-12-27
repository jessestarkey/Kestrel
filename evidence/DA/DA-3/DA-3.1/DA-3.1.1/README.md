# DA-3.1.1: FIPS 140-Validated Module Selection and Inventory

**Amended 2028-01-30.** Under CCB-2027-084, SABER v2.0 has the module inventory also record the algorithms each system uses through each module. Each cryptographic inventory entry now names its module, and a check requires it. Six uses run on a module the repository does not yet record, and DA-3.1.3's estate scan identifies them in Phase 2.

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DA-3.1](https://github.com/jessestarkey/Kestrel/issues/1025) |
| Issue | [#1026](https://github.com/jessestarkey/Kestrel/issues/1026) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, through the KMP |
| Controls supported | SC-13 (full), in part |

## What Was Done

Every cryptographic module KESTREL relies on is inventoried, with the FIPS 140-3 level the KMP requires, the systems that depend on it, and the operating state that keeps it inside its validation. That covers the nShield HSMs, Key Vault Premium, the datalink crypto modules, the RHEL 9 and Windows libraries, PAN-OS, and the provider's platform encryption.

The KMP requires Level 3 for the HSMs, Key Vault Premium's HSM-backed keys, and the datalink crypto modules, and the inventory's check enforces it. Each module's CMVP certificate number and validated version are recorded when it is procured.

## Artifacts

| Artifact | Kind |
|---|---|
| [The module inventory, `infra/crypto/fips-modules.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/fips-modules.yaml), and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check.py) | Real, in this repository |
| [KMP, Section 1, Modules](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines) | Real, in this repository |
| [Decision CCB-2027-004](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each module's CMVP certificate, checked against the CMVP listing at procurement | Notional, would exist in a live system |

## How It Was Verified

- The inventory check passes in the Validate infrastructure workflow, including the Level 3 requirement.
