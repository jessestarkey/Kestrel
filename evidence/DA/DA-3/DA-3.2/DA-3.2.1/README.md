# DA-3.2.1: Cryptographic Inventory for PQC Migration

**Amended 2028-01-30.** Under CCB-2027-084, SABER v2.0 builds this inventory from the module inventory's entries rather than keeping the two apart. Each entry now names the module it runs on, by its id in `fips-modules.yaml`.

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-03, on the demo clock |
| Story | [DA-3.2](https://github.com/jessestarkey/Kestrel/issues/1030) |
| Issue | [#1031](https://github.com/jessestarkey/Kestrel/issues/1031) |
| Performed by | Platform Team, with the PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | None, since no SP 800-53 control covers post-quantum transition planning |

## What Was Done

NSA's advisory PP-26-4956, of December 2026, asks first for an inventory of where cryptography is used. The [cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) records 19 uses across TLS, IPsec, SSH, the program PKI, code signing, the CAC, the datalinks, and DNSSEC. For each one it gives the product, owner, and algorithms, and where it stands against CNSA 1.0 and 2.0. It also flags what is long-lived, mission critical, internet facing, or widely depended on, and names the path to CNSA 2.0, and it records that KESTREL has no Wi-Fi network in its boundary.

Eight uses meet CNSA 1.0, two are provider endpoints, and three meet it except for something the product will not let KESTREL remove. The CAC's RSA-2048 certificates are the one use that falls below CNSA 1.0. Five have algorithms the repository does not yet record, and the inventory says so rather than guessing. Each of the nine that fall short has a mitigation with its criticality, path, and review date.

The advisory's TLS actions were taken at the same time. The edge takes TLS 1.3 except the partner API, Splunk's listeners take only CNSA suites on P-384, and [two Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/weak-cryptography.yaml) flag TLS and SSH sessions below the CNSA baseline. The whole inventory is reviewed each year, first due 2028-11-03 as issue #1639.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_inventory.py), and [its test of broken inventories](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_check_inventory.py) | Real, in this repository |
| [The weak-cryptography detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/weak-cryptography.yaml) | Real, in this repository |
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf), with its TLS 1.3 profile | Real, in this repository |
| The provider items appgw-tls13-suites, keyvault-pqc-signing, and dod-pki-cnsa2 in [the Provider Authorization Register](https://github.com/jessestarkey/Kestrel/wiki/Provider-Authorization-Register) | Real, in this repository |
| [NSA Cybersecurity Advisory PP-26-4956](https://github.com/jessestarkey/Kestrel/blob/main/injects/CSA_Immediate_Actions_Push_Toward_PQC.pdf) | Public guidance, filed in this repository |
| [KMP, Section 1, TLS and Algorithm Baselines](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines), version 0.8 | Real, in this repository |
| [Decision CCB-2027-032](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A discovery tool's scan confirming the inventory against live traffic | Notional, would exist in a live system |

## How It Was Verified

- The inventory check confirms each entry is complete and that none is claimed as CNSA while using an unapproved algorithm. It also confirms each entry short of CNSA 1.0 has a mitigation, and that the inventory matches the PKI profiles, the vault signing keys, the circuits, Splunk, and the edge. A test proves seven broken inventories are rejected, and both run in the Validate infrastructure workflow.
- The edge test confirms every analyst listener takes TLS 1.3 only, and the Splunk check rejects a listener that allows P-256.
