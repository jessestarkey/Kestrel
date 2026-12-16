# NE-1.2.3: IPv6 and Dual-Stack Disposition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-1.2](https://github.com/jessestarkey/Kestrel/issues/328) |
| Issue | [#331](https://github.com/jessestarkey/Kestrel/issues/331) |
| Performed by | Platform Team, with the Security Team (ISSO, Tomás Herrera) |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

The Platform Team decided the address family for each location, and every location runs IPv4 only. The SIP, the CMP, and the SSP had said the cloud and the data center run dual-stack with every rule written for both families. Nothing was built that way. No spoke, segment, or rule base address was IPv6, so the claim described a second address family nobody filtered.

On one hand, dual-stack would follow the federal push toward IPv6. On the other hand, no KESTREL service requires it, Azure's private endpoints accept only IPv4, and the circuits and partners connect over IPv4. Building IPv6 rules, flow logs, and first-hop protections for traffic that never flows would add attack surface without a mission reason. The design intent now enables IPv6 only where a service requires it, and the SIP and SSP say so.

The disposition is enforced in three places:
1. IPv6 is turned off on each device, and the ground segment firewall drops it at each site's conduit.
2. Every rule base address is IPv4, and every allow rule names at least one, so IPv6 cannot match an allow rule and the last rule denies it. No allow rule names an application that tunnels IPv6 inside IPv4.
3. A check fails on any IPv6 prefix in a spoke, a segment, or the rule base, and the ACI root's test fails on an IPv6 gateway.

A location moves to dual-stack only through the CMP's change process, with its IPv6 rules, flow logs, and first-hop protections built at the same time.

Nevertheless, two points need confirmation. The firewalls must inspect IPv6 for the rule base to deny it, which is a template setting the provider cannot set. Additionally, DoD and OMB policy may expect public-facing services to answer over IPv6.

Items to confirm on a live system:
- That IPv6 firewalling is on in the hubs' template, on each firewall's first STIG review.
- Whether DISA's internet access points present KESTREL's public names over IPv6, which the PMO ISSE confirms with DISA before the connection approval.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/device-baselines.yaml), `ipv6`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_device_baselines.py) and its test | Real, in this repository |
| [The ACI root's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/tests/aci.tftest.hcl) | Real, in this repository |
| [The SADD's design intent for NE-1.2](https://github.com/jessestarkey/Kestrel/blob/main/tools/sadd/intent/NE-1.2.md) | Real, in this repository |
| The template change record turning IPv6 firewalling on | Notional |

## How It Was Verified

- The check passes on the current spokes, segments, and rule base, and its test rejects an unknown disposition and a rule base that allows a tunneling application.
- The ACI root's OpenTofu test confirms no bridge domain gateway carries an IPv6 address.
