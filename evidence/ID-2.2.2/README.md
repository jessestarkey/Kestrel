# ID-2.2.2: Credential Revocation and Renewal

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Program Office for DoD revocation requests |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | IA-5 (partial) |

## What Was Done

KESTREL cannot revoke a DoD certificate, so it stops trusting the card. A playbook removes the card's bindings and ends the account's Entra ID sessions and refresh tokens. It runs within one hour of a reported loss or a suspected compromise, and within 24 hours of a departure. The program office then asks DoD to revoke the card the same day, through the issuing card office or DMDC.

Expiry is DoD's to manage. A reissued card is bound again before the old binding is removed, and the binding playbook replaces the old card's mapping rather than adding a second.

## Artifacts

| Artifact | Kind |
|---|---|
| [The credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/credentials.yaml) | Real, in this repository |
| [The revocation playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/revoke-cac-binding.yml) | Real, in this repository |
| [The card binding playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/bind-cac.yml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 | Real, in this repository |
| Revocation runs and the DoD revocation requests | Notional, would exist in a live system |

## How It Was Verified

- [The credential check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_credentials.py) fails if a loss or compromise is handled in more than an hour, a departure in more than a day, or the playbook leaves cloud sessions running. It also fails if a reissued card is not bound again. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_credentials.py) breaks each rule.
- It runs in the Validate infrastructure workflow.
