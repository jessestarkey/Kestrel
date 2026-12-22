# Delivery: Station manufacturer's validation of software 7.4.2

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the ground control station manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The ground control station manufacturer, under its support agreement |
| Delivered | Advisory SA-2029-01 and its validation report for station software 7.4.2 on KESTREL's station configuration (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | DI-4.8.5 |

## What Was Delivered

The manufacturer released station software 7.4.2 on 2029-01-22, fixing a flaw in the station's update service that its advisory rates as high severity. The validation report covers three things. First, it names hardware revision C, which every KESTREL station runs. Second, it names KESTREL's station baseline from the CMP, with the program PKI device certificate and the datalink terminal software KESTREL loads. Third, it lists the regression tests the manufacturer ran on that configuration, including the datalink link test and the launch control interface.

The flaw needs network access to the update service, which KESTREL's conduits allow only from the IT/OT DMZ's staging servers. ACAS cannot scan the stations, so the Security Team tiered the finding by hand under VPMP Section 2, and it fell in the 60-day tier.

## What It Allows KESTREL to Build

- The fix's entry in `infra/vpmp/fleet-patches.yaml`, with its trial on the spare station and its window (DI-4.8.5).

## Limits and Open Terms

- The validation covers hardware revision C only. A station of another revision would need its own validation before loading.
- The manufacturer supports a rollback to 7.4.1 for 90 days after release, so a failed post-window check must be found before then.
