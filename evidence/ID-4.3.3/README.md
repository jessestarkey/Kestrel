# ID-4.3.3: Activation Workflows

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.3](https://github.com/jessestarkey/Kestrel/issues/142) |
| Issue | [#145](https://github.com/jessestarkey/Kestrel/issues/145) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-2(6) (partial) |

## What Was Done

Activating a privileged group or role asks for a justification and a fresh certificate sign-in, which is AMP Section 2's step-up for Tier 0 and Tier 1 roles. A Tier 0 activation also waits for another Tier 0 administrator's approval, and PIM never lets a requester approve their own activation.

On premises and in the fleet, an administrator requests the account in CyberArk with a reason, as the Master Policy requires. For the HSM, PKI, and backup safes, one of the safe's approvers must approve first.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The PIM for Groups policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The Azure role PIM policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [The CyberArk safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/cyberark-safes.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The activation and approval records in PIM and CyberArk | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The Entra and management group tests confirm every assignment expires, every activation needs a justification and a fresh certificate sign-in, and Tier 0 takes one hour with approval.
