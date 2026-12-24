# ID-4.5.7: Maintenance Tool and Diagnostic Equipment Inspection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#159](https://github.com/jessestarkey/Kestrel/issues/159) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-3(1) (partial), MA-3(2) (partial) |

## What Was Done

Every tool brought to fleet equipment is now inspected at the site's tool inspection station before the window. The station is a standalone scanning workstation in the site's controlled area that never joins a network. The register lists five tools, and each says how it is checked for modification and how its media is scanned.

- The site's maintenance console laptop.
- The aircraft loading tool.
- The launcher console kit.
- KESTREL-issued transfer media.
- A manufacturer engineer's own laptop, brought on site under escort.

A tool that fails stays out of the window and is quarantined in the site's tool cage. Each result is filed on the maintainer's request, and the decision script keeps out anyone whose tool has no passed inspection.

Items to confirm on a live system:
- The tool inspection station at each operating site and its weekly signature delivery.

## Artifacts

| Artifact | Kind |
|---|---|
| [The maintenance window register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows.yaml), inspection | Real, in this repository |
| [The first window record](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows/WIN-2029-0001.yaml), inspections | Notional, an internal exercise awaiting its bench date |

## How It Was Verified

- The check confirms every tool on a window record is on the inspection list and passed for its maintainer.
- Its test rejects a record with an unlisted tool and one with a failed inspection, and a tool with no media scan.
