# DA-3.2.3: Crypto-Agility Design Requirements

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-03, on the demo clock |
| Story | [DA-3.2](https://github.com/jessestarkey/Kestrel/issues/1030) |
| Issue | [#1033](https://github.com/jessestarkey/Kestrel/issues/1033) |
| Performed by | PMO ISSE, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | None, since no SP 800-53 control covers post-quantum transition planning |

## What Was Done

KMP Section 1 now sets five crypto-agility requirements for every design. First, each algorithm choice is a setting held in one place in the repository, so changing it is one merge request. Keys and certificates rotate by automation, so a new algorithm reaches every holder on its next rotation. Each new design and contract states how it will support ML-KEM-1024 and ML-DSA-87 or LMS. Every new cryptographic use enters the inventory before it ships, and hybrid key exchange follows IETF RFC 10024.

The SCRM Plan, version 0.3, adds the post-quantum readiness questions that ASD's ACSC, CISA, and NSA published. Every supplier of a product that uses public-key cryptography answers them, and the answers are recorded against the product's inventory entry.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_inventory.py), and [its test of broken inventories](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_check_inventory.py) | Real, in this repository |
| [SCRM Plan, Section 3, Contract Security Requirements](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan#3-contract-security-requirements), version 0.3 | Real, in this repository |
| [KMP, Section 1, TLS and Algorithm Baselines](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines), version 0.8 | Real, in this repository |
| [Decision CCB-2027-032](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each supplier's answers to the readiness questions | Notional, would exist in a live system |

## How It Was Verified

- The inventory check confirms each entry is complete and that none is claimed as CNSA while using an unapproved algorithm. It also confirms each entry short of CNSA 1.0 has a mitigation, and that the inventory matches the PKI profiles, the vault signing keys, the circuits, Splunk, and the edge. A test proves seven broken inventories are rejected, and both run in the Validate infrastructure workflow.
