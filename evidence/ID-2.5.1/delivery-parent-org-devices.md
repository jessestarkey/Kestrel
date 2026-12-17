# Delivery: the parent organization's managed device egress

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the parent organization would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The parent organization, under interconnection security agreement KESTREL-ISA-2027-04 |
| Delivered | The parent organization's device compliance attestation and the egress range of its managed devices (notional) |
| Delivery date | DATE-PENDING |
| Received by | Program Office (PMO ISSE), Jordan Ellery |
| Unblocks | ID-2.5.1, ID-2.5.2 |

## What Was Delivered

Program office staff reach KESTREL from the parent organization's managed devices over F38, through the identity-aware proxy alone. The agreement already made the parent organization responsible for keeping those devices compliant and attesting to it. This delivery is that attestation, in two parts.

First, the egress. The parent organization's managed devices reach the internet through its enterprise network's own egress, one published address range. A device is admitted to the enterprise network only after the organization's network access control passes it, including when it connects remotely.

Second, the posture check. The organization's check requires a managed device with an encrypted disk, a supported operating system patched within 30 days, and running, current endpoint protection. A device that fails is quarantined within 15 minutes. The organization's CIO signed the attestation, and it is renewed each year with the agreement.

## What It Allows KESTREL to Build

- The parent organization's named location and the Conditional Access policy that refuses a program office sign-in to the proxy from anywhere else (ID-2.5.1).
- The program office row of AMP Section 7's decision table (ID-2.5.2).

## Limits and Open Terms

- As with the performer, the signal is the network a sign-in comes from, so the organization's own network access control carries the per-device check.
- An unmanaged device inside the enterprise network would share the egress. The attestation states that none is admitted, and the annual review rechecks it.
- The attestation is renewed by 2028-12-30, with the agreement.
