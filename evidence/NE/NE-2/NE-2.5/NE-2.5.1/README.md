# NE-2.5.1: Network Layer DDoS Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [NE-2.5](https://github.com/jessestarkey/Kestrel/issues/389) |
| Issue | [#390](https://github.com/jessestarkey/Kestrel/issues/390) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5(2) |

## What Was Done

DISA's internet access points and the Boundary Cloud Access Point absorb volumetric and protocol floods upstream, which KESTREL inherits under the connection approval. DISA confirmed the protection as a delivery.

KESTREL holds no public IP address in Azure, and the IL5 secure configuration denies one, so no Azure DDoS Network Protection plan is deployed. Behind the access point, every hub zone has flood thresholds that alarm, throttle, and then drop.

## Artifacts

| Artifact | Kind |
|---|---|
| [The denial-of-service register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ddos.yaml) | Real, in this repository |
| [DISA's confirmation](delivery-bcap-ddos.md) | Notional delivery |
| [The zone protection profiles](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) | Real, in this repository |
| [The denial-of-service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ddos.py) | Real, in this repository |
| The [CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 10, denial-of-service protection | Real, in this repository |

## How It Was Verified

- The denial-of-service check confirms no root builds a public IP address and that the IL5 secure configuration denies one.
- It confirms DISA is current in the inherited provider register with the connection approval, and the panorama tests confirm every zone has its profile.
