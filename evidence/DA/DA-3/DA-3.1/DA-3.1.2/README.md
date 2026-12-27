# DA-3.1.2: Approved Cryptographic Algorithm/Protocol Baseline Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DA-3.1](https://github.com/jessestarkey/Kestrel/issues/1025) |
| Issue | [#1027](https://github.com/jessestarkey/Kestrel/issues/1027) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, through the KMP |
| Controls supported | SC-13 (full), in part |

## What Was Done

The KMP publishes the approved algorithms by cryptographic use, under CNSA as CNSSP 15 requires. They are AES-256 at rest, TLS 1.2 or later in transit with named suites, P-384 or RSA-3072 for key establishment and signatures, and SHA-384 or SHA-512 for hashing. Its exception path runs through the policy exception process.

The baseline is enforced twice. The cryptographic baseline initiative in Azure Policy denies storage and SQL below TLS 1.2, and Key Vault keys below RSA-3072 or on any curve but P-384. Conftest checks each OpenTofu plan against the same rules before it applies. Scanning for anything that slips past both is Phase 2 work.

## Artifacts

| Artifact | Kind |
|---|---|
| [KMP, Section 1, TLS and Algorithm Baselines](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines) | Real, in this repository |
| [The cryptographic baseline initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-crypto-baseline.json) | Real, in this repository |
| [The plan rules, `infra/policy/opa/crypto.rego`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/crypto.rego), with tests | Real, in this repository |
| [Decision CCB-2027-004](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [Decision CCB-2027-001](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A compliance export showing the initiative assigned at the management group | Notional, would exist in a live system |

## How It Was Verified

- The plan rule tests pass, including denial of a 2048-bit RSA key and of a P-256 key, and acceptance of RSA-3072 and P-384.
