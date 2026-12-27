# ID-4.4.1: Privileged Credential Vaulting and Checkout

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.4](https://github.com/jessestarkey/Kestrel/issues/147) |
| Issue | [#148](https://github.com/jessestarkey/Kestrel/issues/148) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | IA-5(6) (partial), AC-2(9) (partial) |

## What Was Done

Each class of built-in administrative account has its own CyberArk safe: the HSMs, the certificate authorities, the network appliances, the KVM hosts, the management controllers, the database engines, the Veeam servers, and the ground segment. The central policy manager manages every account in them and rotates each password after it is used, so a value is bound to one attributable checkout.

The safes and their members are built by the [cyberark_safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes) from the policy file, using the PAM REST API's documented fields. CyberArk's Master Policy turns on exclusive one-time access for the whole vault. Its REST API cannot reach that policy, so a Tier 0 administrator sets it in the console, and each quarterly review confirms it against the file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The CyberArk safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/cyberark-safes.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The accounts onboarded into each safe, and the CPM rotation history | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The safe settings test confirms users connect only through PSM and never retrieve a password, and the HSM, PKI, and backup safes need an approver who is not one of their users. The test runs with ansible-lint in the Validate infrastructure workflow.
