# NE-2.7.9: Idle Network Connection Termination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-10 |

## What Was Done

Each server or gateway that ends a remote session's connection now has its idle limit in the remote access register. The desktops end after 15 idle minutes, and RHEL SSH and network device management after 10.

Windows servers gained the same 15-minute idle and disconnected limits through the remote access hardening role. The check compares each limit with the file that sets it, and fails any limit over AMP Section 7's 15 minutes.

Items to confirm on a live system:
- A Windows server under the role ends an idle RDP session after 15 minutes. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |
| [The remote access hardening role's defaults](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/remote_access_hardening/defaults/main.yml) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/remote-access-settings.yml) | Real, in this repository |

## How It Was Verified

- The remote access check passes, and its test rejects a limit over 15 minutes and a limit that differs from its source.
- The role's settings test asserts both Windows limits.
