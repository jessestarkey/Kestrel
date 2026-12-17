# NE-2.7.3: Remote Access Key Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17(2) (partial) |

## What Was Done

KMP Section 6 now covers the keys and certificates behind remote sessions. It lists each kind, where it is held, what rotates it, and what revokes it, and the remote access register holds the same list.

Brokered SSH keys live in CyberArk, which rotates them every 90 days. Host keys are ECDSA P-384, set by the remote access hardening role. RDP server certificates come from AD CS autoenrollment. User credentials are CACs and ECA tokens.

No user key reaches a server, since every session is brokered or signed in by certificate. The check fails if the register and KMP Section 6 list different kinds.

Items to confirm on a live system:
- CyberArk's platform for brokered SSH keys rotates them at 90 days. Platform Team (Tier 0 administrators), by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |
| [KMP Section 6](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan) | Real, in this repository |
| CyberArk's rotation records for the brokered keys | Notional |

## How It Was Verified

- The remote access check passes, and its test rejects a credential kind missing from the KMP.
