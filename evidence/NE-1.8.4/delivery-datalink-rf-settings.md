# Delivery: Datalink antenna and transmit power settings

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the aircraft and ground station manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft and ground station manufacturer, which supplies the ground data terminals and the aircraft datalink radios |
| Delivered | The datalink radio settings document for KESTREL's mission range, naming each antenna and its transmit power setting, and the terminal's acceptance procedure (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | NE-1.8.4 |

## What Was Delivered

The manufacturer delivered two documents. First, the radio settings document, which names the ground data terminal antenna and the airborne datalink antenna, and the transmit power each uses for KESTREL's stated mission range. Second, the acceptance procedure, which shows how a maintainer reads each setting from a terminal and an aircraft without changing it.

The settings are fixed by the manufacturer. A maintainer cannot raise the power above the documented setting through any interface the terminal exposes, and a lower setting would shorten the range below the mission's need.

## What It Allows KESTREL to Build

- The calibration block in the wireless register, `infra/network/wireless.yaml`, with each permitted radio's antenna, power, and setter (NE-1.8.4).
- The survey procedure, first run on the spares bench before any operating site takes the settings.

## Limits and Open Terms

- The document states the settings, not a measured footprint. The bench survey records the measured footprint around the bench facility.
- A change to the mission range would need a new settings document, and the wireless register's survey triggers would then require a new survey.
