# ID-1.2.4: External User Sponsorship and Local Identity Binding

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-29, on the demo clock |
| Story | [ID-1.2](https://github.com/jessestarkey/Kestrel/issues/11) |
| Issue | [#15](https://github.com/jessestarkey/Kestrel/issues/15) |
| Performed by | IT Operations, with Fleet Operations as sponsor |
| Approved by | Configuration Control Board, through AMP version 2.1 and CCB-2027-083 |
| Controls supported | IA-12(6) (full) |

## What Was Done

A vendor engineer's account is created only when Fleet Operations' operations lead, the vendor pool's approver, sponsors the vendor's request for one support case. A playbook that Ansible Automation Platform runs creates the account in the Support OU. The account names the sponsor as its manager, expires with the case after at most 30 days, and requires smart card logon. It is bound to the subject key identifier of the one ECA certificate the vendor presented.

The ECA's proofing is accepted at IAL2, as AMP Section 1 sets for vendors, under the sponsor's vouching. Entra Connect synchronizes the binding to Entra ID, which the first vendor account confirms under CCB-2027-083's condition.

## Artifacts

| Artifact | Kind |
|---|---|
| [The external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) | Real, in this repository |
| [The vendor account playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/create-vendor-account.yml) | Real, in this repository |
| [AMP version 2.1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management), Section 1 | Real, in this repository |
| The first sponsored vendor account and its Jira request | Notional, would exist in a live system |

## How It Was Verified

- [The external trust check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_external_trust.py) fails if the sponsor is not the vendor pool's approver, if accounts can outlast 30 days, or if the binding changes. It also fails if the playbook stops capping the expiry, binding the certificate, or naming the sponsor.
- ansible-lint checks the playbook, and the playbook refuses a request with no case, a longer expiry, or a malformed key identifier.
