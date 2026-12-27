# ID-1.2.1: External PKI Trust Chain Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-29, on the demo clock |
| Story | [ID-1.2](https://github.com/jessestarkey/Kestrel/issues/11) |
| Issue | [#12](https://github.com/jessestarkey/Kestrel/issues/12) |
| Performed by | IT Operations, with the Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version 2.1 and CCB-2027-083 |
| Controls supported | IA-8 (full), IA-8(1) (partial), IA-8(2) (partial), IA-8(5) (full) |
| Revised | 2030-06-10, by Kendra Voss, ISSO. IA-8 (full) and IA-8(1) (partial) were added to Controls supported on 2030-04-24 under POAM-2030-008, since this trust chain work is what identifies and authenticates people outside the organization. The work and its date above are unchanged |

## What Was Done

The external trust register lists every certificate authority Entra ID trusts for sign-in, and the Entra root builds Entra ID's PKI trust store from it. The DoD PKI roots and CAC issuing authorities serve every user, the ECA root and two ECA issuing authorities serve only vendor engineers, and KESTREL's break-glass CA serves only the break-glass accounts. Partner nations' authorities join in Phase 3.

The program PKI's list of external anchors now points to the register for sign-in. DoD Root CA 4 and 5, the ECC roots no CAC chains to, stay trusted for edge server TLS only. A script verifies each certificate file against the register's SHA-256 before the Entra root's plan, and refuses the demo's notional hashes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) | Real, in this repository |
| [The trust store, certificate sign-in method, and vendor access package](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/external-trust.tf) | Real, in this repository |
| [The certificate verification script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/trust_anchor_vars.py) | Real, in this repository |
| [AMP version 2.1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 and the Appendix | Real, in this repository |
| The certificates from DISA's PKI bundles and the ECA providers, and their real hashes | Notional, would exist in a live system |

## How It Was Verified

- [The external trust check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_external_trust.py) fails if an authority lacks a key identifier, a hash, or a CRL, has expired, or is scoped wider than its PKI allows. It also fails if a root the program PKI trusts for sign-in is missing, or a partner authority appears before Phase 3. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_external_trust.py) breaks the register 17 ways, and the check rejects each.
- The Entra root's OpenTofu tests confirm every Phase 1 authority is in the trust store and every ECA authority signs in only vendors.
