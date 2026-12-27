# NE-2.12.1: PPSM Registration and CAL (category assurance list) Alignment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [NE-2.12](https://github.com/jessestarkey/Kestrel/issues/430) |
| Issue | [#431](https://github.com/jessestarkey/Kestrel/issues/431) |
| Performed by | Security Team (ISSO, Priya Raman) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(3) (partial) |

## What Was Done

DoDI 8551.01 requires every port, protocol, and service crossing a DoD boundary to be declared in the PPSM Registry. DISA's connection approval needs the registry's tracking identifier, so registration had to come before the access point connection. The Security Team derived KESTREL's registration from the firewall rule base and the circuit design rather than from a hand-written list. It registered nine entries across four boundaries in the NIPRNet registry:
- **The Boundary Cloud Access Point:** HTTPS inbound to the DMZ edge, and HTTPS outbound for the mirror, advisory feeds, the tenant, the DNS threat feed, and the cross domain gateway. HTTP goes out for revocation only.
- **DISA's internet access points:** the DMZ's HTTPS listener, since partners and the performer reach it from the internet.
- **The data center's DISN egress:** HTTPS to the CSSP, the tenant, the threat feed, and paging, HTTP for revocation, and NTP to the two DoD time servers.
- **The circuits:** IKEv2 and ESP for the IPsec tunnel in each of the three circuits.

Each entry records the program's reading of its CAL category and the mitigation that category requires. Every entry is permitted or permitted with a mitigation, so none needed retiring. HTTP is allowed only to DISA's signed revocation hosts, and NTP only from the time segment to the named servers.

Deriving the registration from the rule base also catches the less obvious crossings, such as the Platform Prod resolvers pulling the DNS threat feed through the access point. F28's media has no network crossing, so it is excluded. F33's operating site backhaul has no tunnel design yet, so its registration is pending with Fleet Operations by 2028-12-31.

Items to confirm on a live system:
- Each entry's category against the current CAL on DISA's PPSM site, which needs a CAC.
- The tracking identifier the registry assigns, which the connection approval cites.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PPS baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ppsm.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ppsm.py) | Real, in this repository |
| The registration in the DoD PPSM Registry | Notional |
