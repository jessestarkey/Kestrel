# NE-2.7.4: Virtual Desktop Isolation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17 (partial) |

## What Was Done

Each VDI host pool now has a subnet of its own. The VDI spoke's single host range became five subnets, one each for the platform, developer, ML, CSSP, and vendor pools.

The hub firewalls admit each pool only to what its users need. Every pool reaches shared services and DNS. The platform and vendor pools reach the privileged access platform, the ML pool reaches the ML workspaces, and the developer pool reaches the coding agent. The CSSP pool reaches Splunk alone, which closes the open finding behind POAM-2028-001, and IRP Section 8 now describes that access.

The VDI root builds Windows session hosts on the spoke's dedicated hosts, in their pool's subnet, with Secure Boot, a vTPM, encryption at host, and Entra sign-in. The provider confirmed that session hosts may run on dedicated hosts (see [the delivery record](delivery-avd-dedicated-hosts.md)).

Each pool's desktop passes nothing but display and sign-in to the user's device. Drives, the clipboard, printers, USB devices, cameras, and serial ports are refused, and smart cards and passkeys pass through for sign-in. Each pool's Entra group is its only grant, applied from a privileged access workstation.

Items to confirm on a live system:
- The desktop agent installs from Artifactory's generic repository and registers each host. Platform Team, by 2028-08-31.
- Session hosts need nothing beyond shared services and DNS to sign in and license Windows. Platform Team, by 2028-08-31.
- The custom RDP properties take effect on a pooled desktop. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The VDI spoke's pool subnets](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spokes/vdi.tfvars) | Real, in this repository |
| [The VDI root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/vdi/), with its tests | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), rules f51 to f54, f37, and f17 for the pools | Real, in this repository |
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |
| [IRP Section 8](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan) | Real, in this repository |
| [The provider's confirmation](delivery-avd-dedicated-hosts.md) | Notional |

## How It Was Verified

- The remote access check passes, and its test rejects a pool range that differs from its subnet and clipboard or drive redirection turned on.
- The VDI root's tests prove each host sits in its pool's subnet on a dedicated host, and that a pool without its group is refused.
- The rule base, flow, and segment checks pass on the new subnets and rules.
