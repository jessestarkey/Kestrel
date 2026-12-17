# Delivery: The Equipment Manufacturers' Provenance Evidence

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Party | The aircraft, ground control station, and launch equipment manufacturer, both payload vendors, and the data center hardware manufacturers (Entrust, Palo Alto Networks, Cisco, Microchip, NetApp, Bastille, and Yubico) |
| Delivered | Authorized distribution channel statements, firmware signing evidence, and component bills of materials |
| Date | DATE-PENDING |
| Received by | The supply chain lead, with the Platform Team's data center lead and Fleet Operations' operations lead |
| Unblocks | Hardware and Firmware Provenance Verification (`GV-3.4`) |

## What Was Delivered

Each manufacturer delivered the provenance evidence its contract's hardware clauses require. The package has three parts.

1. **Authorized channels.** Each manufacturer stated whether it sells direct or through named authorized resellers, with each reseller's authorization end date. The aircraft manufacturer named its depot exchange as the only channel for spares and repairs.
2. **Firmware evidence.** Each manufacturer delivered its firmware signing certificate and its signed release list of image hashes. Yubico stated that YubiKey firmware cannot be updated in the field, so no firmware evidence applies to it.
3. **Component bills of materials.** The aircraft manufacturer and both payload vendors delivered hardware bills of materials for the stations, avionics, and payloads. Each names the electronic part sources, including the subtier firmware houses.

The manufacturers also gave the reference data inspectors compare against: packaging and seal descriptions, marking reference images, and a serial and lot lookup.

## What It Allows KESTREL to Build

The supply chain lead could write the sourcing requirement for each manufacturer, naming its channels and evidence. The Platform Team could inspect the hardware already in service against the manufacturers' records. Fleet Operations has the reference data it needs for receipt inspection when the fleet arrives in Phase 3.

## Limits and Open Terms

- No manufacturer covers the KVM hosts and the Veeam repository servers, since they have no hardware supplier in the register. That is finding SCRM-17.
- Each reseller authorization has an end date, and a renewed letter is needed before it lapses.
- The firmware evidence also serves Firmware Provenance and Integrity Verification, which starts in Phase 2.
