# Delivery: OT device hardening guides and approved firmware

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the aircraft and ground equipment manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft and ground equipment manufacturer, which supplies the aircraft, the ground control stations, the launch and recovery equipment, and the ground data terminals |
| Delivered | A hardening guide for each device model, the station's list of conflicts with the DISA Windows STIG, its application control policy, and the approved firmware and patch level for each model (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | DI-3.5.1, DI-3.5.3 |

## What Was Delivered

The manufacturer delivered four items. First, one hardening guide per device model, each with its revision, naming every setting KESTREL may change and every one it must leave alone. Second, the station guide's list of DISA Windows STIG rules that conflict with the station software, each with the function it would break. Third, a Windows Defender Application Control policy that permits the station software and the operating system. Fourth, the approved firmware version and patch level for each model, which match the signed release list delivered under hardware and firmware provenance.

## What It Allows KESTREL to Build

- The OT baseline register, `infra/network/ot-baselines.yaml`, with each class's guide, the station's STIG and allow-listing, and each model's approved firmware (DI-3.5.1 and DI-3.5.3).
- The spares bench builds, where Fleet Operations proves each baseline before the fleet integrates.

## Limits and Open Terms

- The site services appliances and the ground segment switch models are not yet fixed, so their guides and firmware are set when each model is chosen.
- Each STIG conflict becomes a recorded deviation under CMP Section 4 only once Fleet Operations confirms it on the spare station.
- A new firmware release needs a new signed release list entry before the register may approve it.
