# ID-2.2.4: Credential Status Checking (OCSP/CRL)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | IA-5(2) (partial) |

## What Was Done

Every person's certificate is checked for revocation at sign-in. Entra ID checks each DoD PKI and ECA authority's CRL, and refuses an authority without one. The domain controllers check DoD's OCSP responders and then its CRLs, over the firewall's revocation category. A playbook sets them to fail a smart card logon whose status they cannot learn. Ground control stations will check a cached list from Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [The credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/credentials.yaml) | Real, in this repository |
| [The NTAuth and domain controller revocation playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-cac-logon.yml) | Real, in this repository |
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 | Real, in this repository |
| Revocation lookups in the domain controller and Entra ID sign-in logs | Notional, would exist in a live system |

## How It Was Verified

- [The credential check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_credentials.py) fails if Entra ID does not require each CRL, the domain controllers ignore an unknown status, or an endpoint sits outside the firewall's revocation category. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_credentials.py) breaks each rule.
- It runs in the Validate infrastructure workflow.
