# NE-1.8.4: Antenna Selection and Transmission Power Calibration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-18(5) |

## What Was Done

The wireless register now records the antenna and transmit power of every permitted radio, the ground data terminals and the aircraft. The datalinks are built to reach aircraft far beyond controlled space, so they cannot meet the enhancement by containment. Each is held instead to the manufacturer's setting for KESTREL's mission range, the least power that range needs, and the link encryption protects the rest.

The manufacturer fixes these settings, so Fleet Operations confirms and records them at each terminal's and aircraft's acceptance. A spectrum analyzer survey of the facility perimeter follows any change to an antenna, a power setting, the facility, or a new operating site. The spares bench is surveyed first. The manufacturer's settings document is filed beside this record.

Items to confirm on a live system:
- The bench survey's readings, filed with the survey record.
- Each terminal's and aircraft's settings, read at acceptance.

## Artifacts

| Artifact | Kind |
|---|---|
| [The wireless register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/wireless.yaml), calibration block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_wireless.py) | Real, in this repository |
| [The manufacturer's delivery](delivery-datalink-rf-settings.md) | Notional |
| The bench survey | Notional, would exist in a live system |

## How It Was Verified

- The wireless check confirms every permitted radio records its antenna, power, and setter from a delivery that exists.
- It confirms the survey names its method, its antenna, power, and facility triggers, and the bench as its first site.
- Its test rejects a radio with no power recorded, a survey with too few triggers, and a survey that skips the bench.
