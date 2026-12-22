# Delivery: Synthetic Format Samples from Payload Vendors A and B

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Party | Payload Vendor A and Payload Vendor B, under their payload contracts |
| Delivered | Synthetic sample files in each vendor's raw format, with the format specification version each was built from |
| Delivery date | DATE-PENDING |
| Received by | Data Team lead |
| Unblocks | Fuzz Testing (`AP-3.6`), for the vendor-format targets AF-04 and AF-05 |

## What Was Delivered

Each vendor built its samples from its format specification rather than from collection, so no file holds real sensor data. The delivery has three parts.

1. **Payload Vendor A.** EO/IR frame files covering every frame type, header version, and compression mode the specification defines, including the largest legal sizes.
2. **Payload Vendor B.** RF capture files covering every capture mode, sample width, and metadata block the specification defines.
3. **Attestation.** A signed statement from each vendor that the samples were generated and contain no collected data.

## What It Allows KESTREL to Build

The Data Team could seed the AF-04 and AF-05 harnesses in Platform Dev/Test without moving raw vendor data out of its zone. Each seed corpus records the specification version it covers, so a format change prompts a new delivery.

## Limits and Open Terms

- The samples cover what each specification documents. Undocumented behavior in a vendor's own SDK is reached only through mutation, so coverage reports decide where the corpus needs more.
- Both contracts treat the samples as vendor proprietary, so they stay in Platform Dev/Test and are never released to partners.
