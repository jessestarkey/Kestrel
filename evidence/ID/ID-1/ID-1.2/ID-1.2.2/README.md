# ID-1.2.2: External Credential Validation and Revocation Checking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-29, on the demo clock |
| Story | [ID-1.2](https://github.com/jessestarkey/Kestrel/issues/11) |
| Issue | [#13](https://github.com/jessestarkey/Kestrel/issues/13) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, through AMP version 2.1 and CCB-2027-083 |
| Controls supported | IA-8(1) (partial), IA-8(5) (full) |
| Revised | 2030-06-10, by Kendra Voss, ISSO. IA-8(1) (partial) was added to Controls supported on 2030-04-24 under POAM-2030-008, since validating PIV credentials from other agencies is what that enhancement asks. The work and its date above are unchanged |

## What Was Done

Certificate sign-in is multifactor and requires every authority to publish a CRL, which Entra ID checks at each sign-in. Entra ID does not use OCSP, and CCB-2027-083 accepted CRL checking as meeting this activity. The offline break-glass CA is the one exemption, because a recovery may have lost the server that publishes its CRL. Its certificates are revoked by removing the authority from the store instead.

Each certificate finds its account by a binding. A CAC binds on its principal name, and an ECA certificate on its subject key identifier. Each vendor certificate therefore signs in one account only.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) | Real, in this repository |
| [The trust store, certificate sign-in method, and vendor access package](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/external-trust.tf) | Real, in this repository |
| [AMP version 2.1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 and the Appendix | Real, in this repository |
| [CCB-2027-083](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |

## How It Was Verified

- [The external trust check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_external_trust.py) fails if revocation stops being required, if an online authority is exempted, or if the break-glass CRL differs from the one the program PKI publishes.
- The Entra root's OpenTofu tests confirm the CRL check is on, only the break-glass CA is exempt, and certificate sign-in is multifactor.
