# ID-2.1.5: Password Security

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-13, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/55) |
| Issue | [#60](https://github.com/jessestarkey/Kestrel/issues/60) |
| Performed by | KESTREL ISSM, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | IA-5(1) (partial) |

## What Was Done

No user role has a password path, so passwords survive only in three residual places. Directory and workstation break-glass passwords and Directory Services Restore Mode are console only, held in CyberArk, and changed after every use. Local administrators use Windows LAPS, every 30 days and after every use.

RHEL 9 local accounts follow the STIG, which the stig_rhel9 role applies: at least 15 characters, no dictionary words, and a 180-day lifetime. The authentication policy file records these rules, and its check rejects a residual password shorter than 15 characters.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, Section 3, Credential and Secret Rotation](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-and-secret-rotation), version 1.1 | Real, in this repository |
| [The authentication policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_authentication.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_authentication.py) | Real, in this repository |
| [The RHEL 9 STIG role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/stig_rhel9) | Real, in this repository |
| [Decision CCB-2027-023](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The LAPS and CyberArk rotation records | Notional, would exist in a live system |

## How It Was Verified

- The authentication check confirms the policy file matches AMP Section 2, and a test proves nine broken policies are rejected, including short residual passwords. Both run in the Validate infrastructure workflow on every change.
