# NE-2.8.2: Telemetry Downlink Authentication and Integrity Protection (CCSDS SDLS)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3(1) (partial), SC-8 (partial), SC-8(1) (partial), SC-40 (partial) |

## What Was Done

The telemetry and payload downlink is protected the same way as the uplink, on the same crypto modules. Every frame is encrypted with AES-256-GCM, so the station drops any frame altered or injected in transit and counts it. Only an aircraft keyed for that site can produce a valid frame, so a spoofed downlink cannot feed false telemetry to the operator.

The downlink keeps a 64-frame replay window rather than none, since live video tolerates frames arriving out of order. A frame repeated, or older than the window, is flagged and dropped. The datalink register records the rule and the key epoch that resets the counter.

Four bench cases prove the downlink on the spares bench. They alter a frame in transit, replay an old burst, transmit from an aircraft keyed for another site, and search the recording for plaintext position and video fields.

Items to confirm on a live system:
- Each downlink bench case's result, recorded in the register.
- That the station drops a replayed frame without freezing the video display, which the manufacturer's specification states.

## Artifacts

| Artifact | Kind |
|---|---|
| [The datalink register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/datalinks.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_datalinks.py), with its test | Real, in this repository |
| [KMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management), datalink keys | Real, in this repository |
| [The module manufacturer's delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/NE-2.8.1/delivery-datalink-crypto.md) | Notional |
| The bench results on the spare aircraft and station | Notional, would exist in a live system |

## How It Was Verified

- The datalink check confirms the downlink is a zone model rule carrying F2, and is encrypted, origin-authenticated, and integrity-protected.
- It confirms the bench covers every protection property on the downlink as well as the uplink.
- Its test rejects an unencrypted downlink, a link with no key epoch, and a link carrying the wrong flow.
