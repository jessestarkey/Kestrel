# Delivery: Circuit carrier agreements

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the circuit carriers would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | Carrier A and Carrier B, which carry KESTREL's three circuits to the DISN meet-me points |
| Delivered | Each carrier's service agreement, its circuit route records, and its own contingency plan summary (notional) |
| Delivery date | DATE-PENDING |
| Received by | IT Operations |
| Unblocks | RC-3.4.2 |

## What Was Delivered

Each carrier delivered three things for its circuits. First, the service agreement, which commits the carrier to honor each circuit's Telecommunications Service Priority restoration level. Second, the circuit route records, which name each circuit's path, its building entry, and its meet-me point. Third, a summary of the carrier's own contingency plan, which KESTREL holds on file as the agreement requires.

The route records show that dc-a enters the data center through the north entry vault, and dc-b through the south entry vault. Neither path shares a conduit or a meet-me point with the other. The alternate site's circuit, alt-a, runs on Carrier A's network to Meet-me point 2.

## What It Allows KESTREL to Build

- The circuit agreements in `tools/contingency/alternate-site.yaml`, checked against the network design in `infra/network/hybrid-connectivity.yaml` (RC-3.4.2).
- The quarterly circuit failover, whose first cycle runs in 2029-01.

## Limits and Open Terms

- Path diversity rests on the carriers' records. IT Operations re-verifies it after any carrier change, circuit move, or reroute notice.
- The alternate site's circuit shares Carrier A with dc-a and Meet-me point 2 with dc-b. The data center keeps one circuit through either failure, as the separation analysis records.
