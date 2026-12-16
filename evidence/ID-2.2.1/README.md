# ID-2.2.1: PIV/CAC Credential Issuance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Program Office for sponsorship |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | IA-5 (partial) |

## What Was Done

KESTREL issues no CAC. DoD PKI issues each one, after the program office's Trusted Agents sponsor the performer in DMDC's Trusted Associate Sponsorship System. KESTREL's part is to bind the card it receives. A playbook reads the card's identity certificate and refuses it unless it chains to DOD ID CA-72 or CA-73, asserts a DoD hardware policy, and passes its revocation check. It then writes the issuer and serial number, the strong mapping the domain controllers require, and the principal name, on which Entra ID binds. An account holds one current card, and smart card logon becomes required.

Only DoD's identity authorities now sit in the directory's NTAuth store, so no program PKI certificate can log on to the domain. Binding real cards waits on DoD PKI and DMDC. The credential register lists the Trusted Agent appointments, the first performer cards, the CAC PIN reset workstations, and Identity Proofing and Enrollment, which is blocked on DoD PKI.

## Artifacts

| Artifact | Kind |
|---|---|
| [The credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/credentials.yaml) | Real, in this repository |
| [The card binding playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/bind-cac.yml) | Real, in this repository |
| [The NTAuth and domain controller revocation playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-cac-logon.yml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 | Real, in this repository |
| Sponsorship records in DMDC and the first bound cards | Notional, would exist in a live system |

## How It Was Verified

- [The credential check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_credentials.py) fails if KESTREL is recorded as an issuer, an issuer is not a DoD identity authority, or the directory binding is a weak mapping. It also fails if NTAuth holds a program authority or nothing records what waits on DoD PKI. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_credentials.py) breaks each rule.
- It runs in the Validate infrastructure workflow.
