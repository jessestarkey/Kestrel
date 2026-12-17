# NE-2.7.1: Private Remote Access

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17(3) (partial) |

## What Was Done

Every remote population now has one named path in the remote access register. Developers and program office staff use the identity-aware proxy. Operators, data scientists, developers using the coding agent, CSSP analysts, and vendors use their own Azure Virtual Desktop host pools.

The new VDI root builds the pools, the workspace, and their private endpoints from the register. Each host pool and the workspace refuse public network access, so clients reach them only through the private endpoints in the DMZ's broker subnet. The private DNS root gained the desktop service's two Government zones.

Only HTTPS crosses the edge's inbound rule. The check fails if the rule base lets SSH, RDP, VNC, or Telnet in from outside, if the entry rule reaches anything but the edge and the brokers, or if a path names a flow the system description lacks.

Items to confirm on a live system:
- The Government private DNS zone names privatelink.wvd.azure.us and privatelink-global.wvd.azure.us. Platform Team, by 2028-08-31.
- A host pool and the workspace accept public network access set to Disabled in Azure Government. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |
| [The VDI root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/vdi/), with its tests | Real, in this repository |
| [The private DNS zones](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/private-dns/kestrel.auto.tfvars) | Real, in this repository |
| The deployed host pools' network settings | Notional |

## How It Was Verified

- The remote access check passes, and its test rejects a path on a flow that does not exist and an entry that admits more than HTTPS.
- The VDI root's tests prove every pool and the workspace refuse public access.
