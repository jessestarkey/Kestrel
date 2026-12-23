# Delivery: The Manufacturers' Offline Configuration Export Methods

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the aircraft and ground equipment manufacturers would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The aircraft manufacturer, the ground control station manufacturer, the launch and recovery equipment manufacturer, and the datalink manufacturer, under their support agreements |
| Delivered | Each manufacturer's supported offline method for exporting its equipment's configuration, logic, and firmware record, with a statement of what each export leaves out (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations, with the Platform Team's backup operators |
| Unblocks | RC-1.4.1, RC-1.4.2, and RC-1.4.3 |

## What Was Delivered

Fleet Operations asked each manufacturer for the export method its support agreement covers, since an unsupported method could void the agreement or stop a device. Each answered for its own equipment, as follows.

- **Ground control station.** The station's configuration export utility writes the station's configuration, mission profiles, and installed software list to one signed archive. It runs on the station during a maintenance window, through the brokered maintenance session, and reads only.
- **Launch and recovery equipment.** The controller's logic exists in two forms. The station's maintenance function holds the source project, with its symbols and comments. The controller holds the compiled program. The manufacturer supports exporting the source project from the station and reading the compiled program back at the maintenance port, never by polling the controller in operation.
- **Aircraft.** The manufacturer's loading tool reads back the firmware version, the loaded configuration, and the onboard model's version manifest at the maintenance port, on the ground only.
- **Ground data terminal.** The terminal's maintenance console exports its configuration to a file, in a maintenance window.

Every manufacturer confirmed that its export excludes the datalink crypto modules' key material. Keys are restored only by a key loader fill under the KMP.

## What It Allows KESTREL to Build

- The OT capture register, with one capture method per class, each read-only and inside a maintenance window (RC-1.4.1).
- The version archive's record of each capture's version and change (RC-1.4.2).
- The restoration agreement's states, since each method also names the manufacturer's supported restore (RC-1.4.3).

## Limits and Open Terms

- No manufacturer supports reading a controller or terminal while it carries live process load, so no capture is taken outside a window.
- The station archive's signature is the manufacturer's own, so KESTREL also records each archive's SHA-256 at capture.
- A manufacturer's new release may change its export format, so each release's validation under VPMP Section 4 confirms the export still restores.
