# GV-3.4.5: Component Disposal and Sanitization Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-12 (partial) |

## What Was Done

The SCRM plan's Section 6 now forbids resale, donation, recycling, or return of a retired component with its storage. Its storage is sanitized first under the media sanitization procedure and Resource Decommissioning Governance.

Each of the 13 hardware classes now has a physical destruction method, such as witnessed destruction of an HSM after zeroization, or crushing a server's chassis and boards. Fleet classes include the OT devices the decommissioning outcome does not reach. Each disposal is recorded with its certificate, and none has happened yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/test_check.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 6 | Real, in this repository |
| [The media sanitization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/media.yaml) | Real, in this repository |

## How It Was Verified

- The check fails when a class has no destruction method, or names a decommissioning procedure that does not exist.
- It fails when a disposal record lacks its certificate or uses a method other than its class sets.
