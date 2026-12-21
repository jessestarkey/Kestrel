# Delivery: The CSSP's View of Defender for Resource Manager

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the CSSP would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, under its service agreement |
| Delivered | Confirmation that the CSSP's analysts see Defender for Resource Manager's alerts, at every severity, in the Defender for Cloud consoles they read through their host pool (notional) |
| Delivery date | DATE-PENDING |
| Received by | ISSM Marcus Oyelaran |
| Unblocks | DE-1.1.1 |

## What Was Delivered

The CSSP confirmed that its existing reader access to the Defender for Cloud consoles shows the new plan's alerts in every subscription, with no change to its host pool or its roles. It also noted KESTREL's severity thresholds. Alerts below a threshold raise no Splunk finding, but the CSSP still sees them in the consoles and in the telemetry KESTREL forwards.

## What It Allows KESTREL to Build

- Defender for Resource Manager in the hub and every spoke, with Low alerts kept for hunting rather than raised (DE-1.1.1).

## Limits and Open Terms

- A suppression rule dismisses an alert in the console too, so KESTREL tells the CSSP's operations center when it makes one.
