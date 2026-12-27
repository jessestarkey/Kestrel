# ID-1.2.6: External User Access Review and Revocation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-29, on the demo clock |
| Story | [ID-1.2](https://github.com/jessestarkey/Kestrel/issues/11) |
| Issue | [#17](https://github.com/jessestarkey/Kestrel/issues/17) |
| Performed by | Fleet Operations, as sponsor, with IT Operations |
| Approved by | Configuration Control Board, through AMP version 2.1 and CCB-2027-083 |
| Controls supported | AC-2 (partial) |

## What Was Done

The vendor access package runs a monthly access review in which each vendor account's sponsor, as its manager, re-attests it within seven days. Access no one re-attests is removed. Separately, every vendor account expires in Active Directory when its case ends, so access ends even before a review if the case closes early.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) | Real, in this repository |
| [The trust store, certificate sign-in method, and vendor access package](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/external-trust.tf) | Real, in this repository |
| [AMP version 2.1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management), Section 1 | Real, in this repository |
| The first monthly review and its decisions | Notional, would exist in a live system |

## How It Was Verified

- [The external trust check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_external_trust.py) fails if the review is not monthly, is not the sponsor's, or keeps access no one re-attests.
- The Entra root's OpenTofu tests confirm the monthly manager review.
