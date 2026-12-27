# ID-2.1.8: Logon Attempt Limits and Authentication Feedback

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-13, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/55) |
| Issue | [#63](https://github.com/jessestarkey/Kestrel/issues/63) |
| Performed by | Platform Team, with the KESTREL ISSM |
| Approved by | Configuration Control Board |
| Controls supported | AC-7, IA-6 |

## What Was Done

Server, workstation, and domain logons lock after three failures in 15 minutes, as the Windows and RHEL 9 STIGs set them. Windows releases the lock after 15 minutes, and RHEL 9 holds it until an administrator releases it. The AMP had allowed five, so the board kept the STIG limit and amended AMP Section 2 to version 1.1.

Privileged role activation locks after three failures until a Tier 0 administrator unlocks it, and each CAC locks itself after three wrong PINs. Cloud sign-in has no password to guess, so the card's PIN lock is the limit there. Every sign-in screen masks the PIN, and failure messages never say which factor was wrong.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, Section 2, Authentication Policy](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), version 1.1 | Real, in this repository |
| [The authentication policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_authentication.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_authentication.py) | Real, in this repository |
| The [Windows](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/stig_windows) and [RHEL 9](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/stig_rhel9) STIG roles | Real, in this repository |
| [Decision CCB-2027-023](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The lockout events in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The authentication check confirms the policy file matches AMP Section 2, and a test proves nine broken policies are rejected, including a limit of five attempts. Both run in the Validate infrastructure workflow on every change.
