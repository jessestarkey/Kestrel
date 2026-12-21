# RC-3.4.2: Alternate Telecommunications Service Agreement and Redundancy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RC-3.4](https://github.com/jessestarkey/Kestrel/issues/1332) |
| Issue | [#1334](https://github.com/jessestarkey/Kestrel/issues/1334) |
| Performed by | IT Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2(2), CP-8, CP-8(1), CP-8(2), CP-8(3), CP-8(4), CP-8(5) |

## What Was Done

Each of KESTREL's three circuits now has an agreement in the alternate site register. The carriers, paths, and meet-me points stay in the network design, and the register adds what the agreements fix. Each circuit names its building entry from the carrier's route records, its priority restoration, and the carrier's contingency plan on file.

The carriers delivered their agreements and route records, and DISA delivered the DISN service records with a Telecommunications Service Priority code for each circuit. Both were received as Notional deliveries. Under that program, a carrier restores and provisions an enrolled circuit ahead of ordinary ones, and each circuit is enrolled before it is needed.

The data center's two circuits share no carrier, path, meet-me point, or building entry, so no single one of them isolates it. The alternate site's circuit shares one carrier and one meet-me point with the data center's circuits, but never both with the same one. Path diversity is verified again after any carrier change, circuit move, or reroute notice.

Production traffic fails from one data center circuit to the other each quarter and runs there for a full business day, from 2029-01. The alternate site's circuit is proven in the yearly failover exercise. The CP's Section 6 states each of these.

Items to confirm on a live system:
- That each circuit's priority code is recorded with the carrier, and that the first quarterly failover carries production load for a full business day.

## Artifacts

| Artifact | Kind |
|---|---|
| [The alternate site register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/alternate-site.yaml), circuits and failover sections, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check_alternate.py) | Real, in this repository |
| [The network design's circuits](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/hybrid-connectivity.yaml) | Real, in this repository |
| [CP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#6-alternate-site-and-telecommunications-arrangements) | Real, in this repository |
| [The carrier agreements delivery](delivery-carrier-agreements.md) and [the DISA delivery](delivery-disa-circuits.md) | Notional |

## How It Was Verified

- The check confirms every circuit in the network design has an agreement with priority restoration, a contingency plan, a building entry, and a delivery record.
- It confirms the data center's circuits share no carrier, path, meet-me point, or building entry, and that no single carrier or meet-me point carries every circuit.
- It confirms the quarterly failover opens after Phase 2 ends, with an owning team.
- CISA's Priority Telecommunications Services pages were read to confirm that the program prioritizes provisioning and restoration and that circuits are enrolled individually.
