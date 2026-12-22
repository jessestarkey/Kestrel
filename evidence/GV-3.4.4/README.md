# GV-3.4.4: Firmware Provenance and Integrity Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team (Tier 0 administrators Owen Pritchard and Lena Marsh), with Fleet Operations for the fleet models |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(15) (partial), SR-4 (partial) |

## What Was Done

Firmware is installed only from the manufacturer or an authorized channel, after verification. A new script compares each image's SHA-256 hash with the manufacturer's signed release list and prints the record. An image that fails is quarantined and reported like a suspect part.

Ten verifications are recorded. Six cover the data center classes. Four cover the approved images of the fleet's models from the OT baseline, verified on the bench before the fleet arrives. Each record names the version, the channel, the method, who verified it, and the device's Assets key.

The requirement itself sits in the SCRM plan's Section 5, and the per-device result in the record the OT device baselines also use.

## Artifacts

| Artifact | Kind |
|---|---|
| [The firmware verification record](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/firmware.yaml) | Real, in this repository |
| [The verification script](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/verify_firmware.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/test_verify_firmware.py) | Real, in this repository |
| [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/test_check.py) | Real, in this repository |
| The Verified firmware attribute on each Assets record | Notional |

## How It Was Verified

- The script test confirms a matching image verifies, and a changed image or an unlisted version is rejected.
- The check fails when a record's method does not match the manufacturer's evidence, its channel is not a source channel, or a fleet version differs from the approved baseline.
- It fails when a class in service with updatable firmware has no verified record.
