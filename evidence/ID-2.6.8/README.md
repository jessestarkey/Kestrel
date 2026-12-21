# ID-2.6.8: Concurrent Session Limits

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-10 (full) |

## What Was Done

AMP Section 7 allows a user three concurrent sessions and a privileged account one. Entra ID and Active Directory set no such limit, so the limit is enforced where a session is brokered. The VDI broker returns a user to an existing session in a pool, as Microsoft's documentation states, and CyberArk's exclusive access lets one person hold a vaulted account at a time.

Everywhere else, Splunk counts sessions. One detection counts each account's Entra ID sessions over the eight-hour maximum, and another raises an administrator account logged on from two devices within an hour.

Items to confirm on a live system:
- The SigninLogs SessionId values against the first records delivered, by the Security Team by 2029-02-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [The continuous authentication detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/continuous-authentication.yaml) | Real, in this repository |
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |

## How It Was Verified

- The session check fails if the limits differ from the AMP, the privileged limit is not tighter, the exclusive access rule is off, or a detection is missing.
- render.py renders both detections, and its check passes.
