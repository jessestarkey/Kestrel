# ID-1.2.3: Partner Identity Provider Federation Trust Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [ID-1.2](https://github.com/jessestarkey/Kestrel/issues/11) |
| Issue | [#14](https://github.com/jessestarkey/Kestrel/issues/14) |
| Performed by | IT Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-8 (full), IA-8(2) (partial), IA-8(4) (full) |
| Revised | 2030-06-10, by Kendra Voss, ISSO. IA-8 (full) was added to Controls supported on 2030-04-24 under POAM-2030-008, since partner federation identifies and authenticates people outside the organization. The work and its date above are unchanged |

## What Was Done

Partner Nation B named its own identity provider in its draft agreement, so KESTREL staged a SAML federation with Entra ID. The external trust register pins its issuer, sign-in address, metadata address, and signing certificate inside the nation's domain. KESTREL reads only a persistent NameID and the email address, and drops role and group claims.

A script builds the Microsoft Graph request and refuses while the agreement is unsigned. A check fails a federation 60 days before its certificate expires, ahead of the 30 days at which Entra ID renews from the metadata. Roles come only from the sponsor's access package, so a partner cannot grant access by asserting one.

Items to confirm on a live system:
- Whether Entra ID passes partner role or group claims into tokens, which the documentation does not state.
- Whether Conditional Access can trust the partner's card sign-in, which the agreement carries as a term meanwhile.
- That the federation create call works in the Azure Government tenant, which the create page lists for US Gov L4 and L5.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml), federation section | Real, in this repository |
| [The federation script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/federation_request.py), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_federation.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_federation.py) | Real, in this repository |
| [AMP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), partner identity providers | Real, in this repository |
| [The Partner Nation B metadata delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-1/ID-1.2/ID-1.2.3/delivery-partner-b-metadata.md) | Notional, a record of an outside delivery |

## How It Was Verified

- The federation check passes with one staged federation.
- Its test rejects 15 broken entries, refuses a request for an unsigned agreement, and builds the request body for a signed one.
