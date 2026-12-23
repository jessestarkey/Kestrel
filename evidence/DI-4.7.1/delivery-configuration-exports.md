# Delivery: Fleet manufacturers' configuration export formats

> **Notional.** KESTREL is fictional, and so is this delivery. It records what real deliveries from the fleet equipment manufacturers would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The ground control station, launch and recovery, datalink, and aircraft manufacturers, under their support agreements |
| Delivered | Each manufacturer's description of the configuration export its maintenance tool writes, and the settings it carries (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | DI-4.7.1 and DI-4.7.2 |

## What Was Delivered

Each manufacturer described the export its own tool writes, read only, from a device in maintenance. The station's tool exports its software version, its application control mode, its local accounts, its anti-malware state, and its removable media policy. The launch and recovery controller's tool exports its firmware and its maintenance accounts, and whether parameter writes are limited to its maintenance mode. The ground data terminal's tool exports its firmware and its management interface settings. The aircraft's loading tool reports the model package the aircraft holds when it connects to a station.

None of the exports changes the device, and each manufacturer confirmed that its tool reads the settings without a restart.

## What It Allows KESTREL to Build

- The window export path and the settings each class is compared on, in `infra/network/ot-drift.yaml` (DI-4.7.1).
- The comparison in `infra/network/ot_drift.py`, which reads the exported values (DI-4.7.2).

## Limits and Open Terms

- The site services appliances' exports are fixed only as each appliance's model is fixed, so for now their firmware alone is compared.
- A manufacturer that changes its export format sends the new description before the release that carries it.
