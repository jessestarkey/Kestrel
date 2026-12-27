# ID-4.6.2: Emergency Account Authentication Protections

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-21, on the demo clock |
| Story | [ID-4.6](https://github.com/jessestarkey/Kestrel/issues/160) |
| Issue | [#162](https://github.com/jessestarkey/Kestrel/issues/162) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with the ISSOs as custodians |
| Approved by | Configuration Control Board, through AMP version 2.0 |
| Controls supported | CP-13 (partial) |

## What Was Done

The two cloud accounts use different phishing-resistant methods, so one failing does not lock out both. One signs in with a YubiKey 5 FIPS Series security key. FIDO2 is enabled for that account alone, with attestation enforced and no self-service registration, so every other user still signs in with a certificate. The other signs in with a certificate on a second YubiKey, issued by the offline break-glass authority, whose revocation list is valid for seven days.

The directory accounts use console-only passwords, under CCSD tailoring action 6, which the AO approved on 2027-10-16. Their recovery cannot depend on the PKI or the directory they may be recovering. Each is limited by Active Directory's logon workstations setting to the named domain controllers and privileged access workstations.

## Artifacts

| Artifact | Kind |
|---|---|
| [The break-glass register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/break-glass.yaml) | Real, in this repository |
| [The FIDO2 method setting](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/break-glass.tf) | Real, in this repository |
| [The break-glass certificate profile](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml) | Real, in this repository |
| [AMP version 2.0](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#11-emergency-access), Section 11 | Real, in this repository |
| The keys, the certificate, and the console passwords in their seals | Notional, would exist in a live system |

## How It Was Verified

- [The break-glass check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_break_glass.py) fails if the cloud accounts share a method, or the certificate comes from any authority but the break-glass one. It also fails if a password account has no named consoles, or names a host that is not a domain controller or workstation. It also fails unless the CCSD records tailoring action 6 as approved. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_break_glass.py) breaks each rule.
- The Entra root's OpenTofu tests confirm FIDO2 targets only the FIDO2 account's group, with attestation enforced.
- Both run in the Validate infrastructure workflow.
