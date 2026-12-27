# ID-2.1.1: Phishing-Resistant Authenticator Selection (PIV/CAC/FIDO2)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-13, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/55) |
| Issue | [#56](https://github.com/jessestarkey/Kestrel/issues/56) |
| Performed by | KESTREL ISSM, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | IA-2(1), IA-2(2), IA-2(8) (partial), IA-2(12) (partial) |

## What Was Done

AMP Section 2 names the hardware certificate as every person's authenticator: the CAC for DoD staff, performers, the CSSP, and testers, an ECA certificate for vendors, and a partner PKI certificate for partners. FIDO2 keys serve only the cloud break-glass accounts, which every sign-in policy excludes.

The selection is now held in [`authentication.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), and the Entra root builds a strength for each population from it, and each strength allows only multifactor certificate sign-in. The DoD strength accepts only the current DoD Medium Hardware policy OIDs, ending in .42, .43, and .44, from the DoD X.509 Certificate Policy, version 11. That version deprecates the older Medium Hardware and PIV-Auth OIDs, so the check rejects them. The vendor strength accepts only the ECA Medium Hardware OID, from the ECA Certificate Policy, version 4.1.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, Section 2, Authentication Policy](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), version 1.1 | Real, in this repository |
| [The authentication policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_authentication.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_authentication.py) | Real, in this repository |
| [The Entra sign-in policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/authentication.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-023](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The strengths and Conditional Access policies in the tenant, and the sign-in logs that show them applied | Notional, would exist in a live system |

## How It Was Verified

- The authentication check confirms the policy file matches AMP Section 2, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The Entra tests confirm every strength allows only multifactor certificates, and the DoD strength accepts its three OIDs and never the deprecated PIV-Auth OID.
