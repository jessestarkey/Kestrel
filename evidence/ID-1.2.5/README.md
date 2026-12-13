# ID-1.2.5: External User Access Authorization Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-29, on the demo clock |
| Story | [ID-1.2](https://github.com/jessestarkey/Kestrel/issues/11) |
| Issue | [#16](https://github.com/jessestarkey/Kestrel/issues/16) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, through AMP version 2.1 and CCB-2027-083 |
| Controls supported | AC-2 (partial) |

## What Was Done

A vendor account joins only the vendor sign-in group, and gets access only through the External Vendor Support access package, which grants the vendor VDI pool. No one can request the package. IT Operations assigns it on the sponsor's approved request, and the assignment ends with the case. The case's CyberArk vendor session is the only other thing a vendor account may hold. The ECA authorities are scoped to the vendor sign-in group, so an ECA certificate cannot sign in any other account.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) | Real, in this repository |
| [The trust store, certificate sign-in method, and vendor access package](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/external-trust.tf) | Real, in this repository |
| [The vendor account playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/create-vendor-account.yml) | Real, in this repository |
| [AMP version 2.1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management), Section 1 | Real, in this repository |

## How It Was Verified

- [The external trust check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_external_trust.py) fails if a vendor account's sign-in group differs from the authentication policy's, or if ECA authorities are scoped beyond vendors.
- The Entra root's OpenTofu tests confirm no one can request the vendor package and an assignment lasts at most 30 days.
