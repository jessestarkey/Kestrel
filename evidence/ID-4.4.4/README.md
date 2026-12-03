# ID-4.4.4: Two-Person Integrity for Designated Privileged Actions

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.4](https://github.com/jessestarkey/Kestrel/issues/147) |
| Issue | [#151](https://github.com/jessestarkey/Kestrel/issues/151) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-3(2) (partial) |

## What Was Done

AMP Section 10 names six two-person actions, and the policy file records where each second person is enforced. HSM key generation, backup, and destruction need the HSMs' card quorum and dual control on the HSM safe. Root and issuing CA operations need dual control on the PKI safe, and changes to Veeam backups need dual control on the backup safe.

On each dual control safe, users must wait for one of the safe's approvers, who is never one of its users. Break-glass retrieval needs the second custodian's sealed half of the password, under AMP Section 11. Deleting audit records needs the board's approval, and widening an agent's scope needs the AI/ML Governance Review Board's.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The CyberArk safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/cyberark-safes.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The dual control approval records in CyberArk | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected, including the backup safe without dual control. Both run in the Validate infrastructure workflow on every change.
- The safe settings test confirms users connect only through PSM and never retrieve a password, and the HSM, PKI, and backup safes need an approver who is not one of their users. The test runs with ansible-lint in the Validate infrastructure workflow.
