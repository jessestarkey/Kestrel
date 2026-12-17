# NE-2.13.1: Designated Access Point Routing Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.13](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(4) (partial) |

## What Was Done

Every flow to or from outside KESTREL's own sites now has a named managed interface in a register. The access point register assigns each boundary flow in the system description to the Boundary Cloud Access Point, the data center hub, or the enterprise cross domain solution. Government media carried into the media intake station is the one exemption, since no network connection exists.

The routing that forces this was already in the spoke module. Every spoke subnet sends its default route to the hub firewalls, ignores learned routes, and turns default outbound access off. The check now holds the module to those settings, and it fails any subnet in any root that leaves default outbound access on.

The provider-native paths around the access point are refused twice. A new Azure Policy definition, kestrel-deny-internet-paths, denies NAT gateways, routes with an internet next hop, and subnets that keep default outbound access. It sits in the IL5 secure configuration initiative beside the existing public IP denial. The check also fails any OpenTofu root that builds a public IP, a NAT gateway, a bastion host, or a point-to-site gateway.

A public network setting is allowed only where a registered policy exemption names its board decision, which today covers the flow log storage account alone. A Splunk detection raises every policy denial of a bypass attempt, so the Platform Team learns who tried it.

The check also fails any rule base zone that reaches the outside without sitting behind a managed interface. A new site or spoke therefore cannot add its own internet path in the rule base.

Items to confirm on a live system:
- The policy alias Microsoft.Network/virtualNetworks/subnets/defaultOutboundAccess is accepted by Azure Policy in Azure Government. Platform Team, by 2028-08-31.
- A compliance scan of the new definition across every subscription shows no existing resource out of compliance. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The access point register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/access-point.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_access_point.py), with its test | Real, in this repository |
| [The internet path denial policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-deny-internet-paths.json) and [the IL5 initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json) | Real, in this repository |
| [The access point detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/access-point.yaml) | Real, in this repository |
| The policy compliance results for every subscription | Notional |

## How It Was Verified

- The access point check passes, and its test proves it rejects 14 broken registers, including a boundary flow with no interface, a spoke module that keeps learned routes, and a root that builds a public path.
- The Azure Policy check passes with the new definition in its initiative.
- The Splunk render and its check pass with the new detections.
