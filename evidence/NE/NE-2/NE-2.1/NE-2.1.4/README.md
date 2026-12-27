# NE-2.1.4: Dedicated Private Circuit Connectivity

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [NE-2.1](https://github.com/jessestarkey/Kestrel/issues/365) |
| Issue | [#369](https://github.com/jessestarkey/Kestrel/issues/369) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(4) (partial) |

## What Was Done

Three circuits ride DISN through the Boundary Cloud Access Point to the cloud hub. The data center’s two come from different carriers on different paths to different meet-me points, and the alternate site has its own.

Each circuit carries an IPsec tunnel between the firewalls, using CNSA algorithms on firewalls in FIPS-CC mode, since the carrier path is not trusted.

## Artifacts

| Artifact | Kind |
|---|---|
| [The circuit and routing design](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/hybrid-connectivity.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check.py), and [the test of broken designs](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check.py) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The carriers’ circuit orders, the ExpressRoute circuits, and the firewalls’ tunnel configuration | Notional, would exist in a live system |

## How It Was Verified

- The check confirms carrier, path, and meet-me diversity, the route through the access point, and the tunnel algorithms. The test confirms that a single-carrier design, a shared meet-me point, a missing tunnel, and a P-256 key exchange are each rejected. The checks and tests run in the Validate infrastructure workflow.
