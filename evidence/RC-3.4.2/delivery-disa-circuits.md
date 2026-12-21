# Delivery: DISN transport and Telecommunications Service Priority

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from DISA would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | DISA network services, which carry KESTREL's circuits over DISN through the access point's meet-me points |
| Delivered | The DISN service records for dc-a, dc-b, and alt-a, and a Telecommunications Service Priority authorization code for each (notional) |
| Delivery date | DATE-PENDING |
| Received by | IT Operations |
| Unblocks | RC-3.4.2 |

## What Was Delivered

DISA delivered two things. First, the service record for each circuit, which confirms its meet-me point at the Boundary Cloud Access Point. Second, a Telecommunications Service Priority authorization code for each circuit, issued through DISA's request to CISA's program. Under that program a carrier restores and provisions an enrolled circuit ahead of ordinary circuits, and each circuit must be enrolled individually before it is needed (CISA, Priority Telecommunications Services).

## What It Allows KESTREL to Build

- The priority entries for each circuit in `tools/contingency/alternate-site.yaml` (RC-3.4.2).
- The CP's Section 6 statement that every circuit is enrolled in advance.

## Limits and Open Terms

- Priority restoration orders the carriers' work. It does not shorten an outage that a carrier cannot repair, which is why the circuits stay diverse.
- A new or moved circuit needs its own authorization code before it carries production traffic.
