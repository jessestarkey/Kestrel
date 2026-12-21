# DI-1.2.2: Industrial Protocol-Aware Asset Fingerprinting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial), CM-8(3) (partial) |

## What Was Done

The sensor register records how each OT device class is fingerprinted. Identity always comes from the traffic, so passive discovery can find a device nobody recorded. Type and firmware come from the traffic where it carries them, such as an aircraft's software version in its telemetry preamble. Otherwise they come from a named Fleet Operations record, such as the launcher's load record.

Guardian parses the site's IT protocols itself. KESTREL's own protocols take decoders written with Guardian's scriptable protocol interface. The datalink payloads are encrypted, so their decoder reads only the frame header, which carries the tail number and the terminal in the clear. The launch and recovery decoder reads every command's opcode, from the manufacturer's document.

The inventory schema gains two object types. Ground segment devices are keyed by hardware address and fed by the sensors. Aircraft are keyed by tail number from Fleet Operations' records. CMP Section 1 now names the sensors as a discovery source.

Items to confirm on a live system:
- That each decoder reads its fields from captured bench traffic.
- The attribute names Guardian's asset records use for firmware and model, which the inventory sync maps.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-sensors.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_sensors.py), with its test | Real, in this repository |
| [The inventory schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) | Real, in this repository |
| [The CMP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults), asset inventory | Real, in this repository |
| The decoders on the bench sensor | Notional, would exist in a live system |

## How It Was Verified

- The sensor check confirms every control system application has a decoder from a filed source, and every connected device class has an identity, type, and firmware fingerprint.
- It confirms identity always comes from the traffic, and the schema has both new object types.
- Its test rejects a class with no fingerprint, an identity from a record only, and a decoder source that is not filed.
