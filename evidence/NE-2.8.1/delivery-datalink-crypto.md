# Delivery: Datalink crypto module security specification

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the datalink crypto module's manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft and ground station manufacturer, which supplies the datalink crypto modules |
| Delivered | The module's security policy, its frame protection specification, its key fill format, and its CMVP certificate (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | NE-2.8.1, NE-2.8.2 |

## What Was Delivered

The manufacturer delivered four documents. First, the module's FIPS 140-3 security policy, validated at Level 3, with its CMVP certificate number. Second, the frame protection specification, which sets AES-256-GCM on every frame with a 128-bit tag. Third, the replay rules, a 64-bit frame counter bound into the tag, with a key epoch that resets it. Fourth, the key fill format, AES-256 key wrap, which the nShield HSMs produce under the datalink card set.

The specification fixes the uplink's replay window at zero, so the aircraft accepts a command only above the highest counter it has seen. The downlink keeps a 64-frame window for video, as the datalink register records.

## What It Allows KESTREL to Build

- The datalink register, `infra/network/datalinks.yaml`, with each link's protection and the bench cases (NE-2.8.1 and NE-2.8.2).
- Its check, which holds the register to the module inventory, the KMP, and the security world.

## Limits and Open Terms

- The CMVP certificate number and the validated firmware version go into `infra/crypto/fips-modules.yaml` when the modules are procured, as that file already provides.
- The keys are symmetric and pre-placed, so the links rely on no quantum-vulnerable public-key algorithm. The cryptographic inventory's datalinks entry still shows its algorithms as not yet recorded, and its owner updates it from this delivery.
- The module's security policy is not CNSA 2.0 certified as a product. The manufacturer confirms the algorithm set only, and the CNSA 2.0 transition plan tracks the rest.
