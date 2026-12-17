# Delivery: DoD authoritative time service assignment

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from DoD's time service would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | DoD's authoritative time service, the U.S. Naval Observatory's Network Time Protocol service |
| Delivered | KESTREL's assignment to two of the service's stratum 1 servers, and the terms of use (notional) |
| Delivery date | DATE-PENDING |
| Received by | Platform Team |
| Unblocks | DE-3.4.1, DE-3.4.2, DE-3.4.3 |

## What Was Delivered

The service confirmed the two servers KESTREL's data center time server may compare against, tick.usno.navy.mil and tock.usno.navy.mil. These are the destinations the rule base's f29-time rule already names, and PPSM entry PPS-07 already registers. The assignment covers one KESTREL source address, the data center's time server, and asks KESTREL to poll no more often than the service's published limit.

The service does not issue authenticated NTP keys to KESTREL. The comparison therefore travels as plain NTP over DISN, which the insecure protocol register already carries as a permitted cleartext exception.

## What It Allows KESTREL to Build

- The time register, `infra/network/time.yaml`, with the data center's server comparing against both assigned servers (DE-3.4.3).
- The Windows and RHEL clients, which take time from KESTREL's own servers rather than from DoD's directly (DE-3.4.1 and DE-3.4.2).

## Limits and Open Terms

- Without authentication, a spoofed DoD response could pull the comparison. The GNSS references discipline the clocks, and the comparison only checks them, so a bad comparison raises an alarm on the appliance rather than moving time.
- The alternate site's server has no assignment of its own, and compares against the data center's server instead.
- If the service later offers authenticated NTP, the Platform Team adds the keys to the data center's server and the cleartext exception is withdrawn.
