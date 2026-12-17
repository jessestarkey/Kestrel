# NE-2.7.7: Split Tunneling Prevention

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(7) |

## What Was Done

KESTREL offers no network tunnel to any remote device, so no remote device can bridge KESTREL and another network. The remote access register records that no tunnel is offered and that no exception exists.

The check fails if any OpenTofu root builds a point-to-site gateway, a VPN server configuration, a VPN client configuration, or a bastion host. Remote users reach only the proxy and the desktops, and a desktop passes nothing but display and sign-in back to the user's device.

Items to confirm on a live system:
- None, since the control is the absence of any tunnel resource, which the check reads from the code.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |

## How It Was Verified

- The remote access check passes, and its test rejects a split tunnel exception and a root that builds a refused tunnel resource.
