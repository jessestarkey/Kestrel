# ID-1.1.3: Binding to Authoritative Source

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-12 (partial), IA-4 (partial) |

## What Was Done

Every CAC holder's account is now anchored to their DoD ID number, written in `employeeID` from their organization's personnel record. Entra Connect Sync copies the anchor to Entra ID, so every credential and entitlement in both directories derives from it. The anchor is assigned once, when the account is staged from the record, and a person holds one user account plus any separate tier account the AMP requires.

The card binding playbook now refuses a card whose principal name carries a different DoD ID number from the account's anchor. A different number is a different identity record, so the person is proofed again rather than bound. The binding itself, by issuer and serial number for the domain and by principal name for Entra ID, is unchanged from the credential register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [The card binding playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/bind-cac.yml) | Real, in this repository |
| [The personnel sync playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml) | Real, in this repository |
| [AMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |

## How It Was Verified

- The enrollment check fails if the anchor is not a ten-digit DoD ID number, the binding playbook differs from the credential register's, or that playbook does not refuse a mismatched card.
- The credential check still passes, so the strong mapping and revocation rules are intact.
- That a CAC principal name carries the DoD ID number before its @mil suffix is a confirm on a live system item for the first bound card.
