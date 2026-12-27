# ID-4.4.2: Privileged Session Brokering

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.4](https://github.com/jessestarkey/Kestrel/issues/147) |
| Issue | [#149](https://github.com/jessestarkey/Kestrel/issues/149) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | IA-2(5) (partial), IA-5(6) (partial) |

## What Was Done

An administrator authenticates to CyberArk with their own CAC, and the session manager then opens the session to the target and injects the shared credential. The safes' users may use accounts but never retrieve them, so the password never reaches the administrator. The Master Policy requires session isolation through the session manager for every privileged account.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The CyberArk safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/cyberark-safes.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The PSM connection components for each platform, and the brokered session records | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The safe settings test confirms users connect only through PSM and never retrieve a password, and the HSM, PKI, and backup safes need an approver who is not one of their users. The test runs with ansible-lint in the Validate infrastructure workflow.
