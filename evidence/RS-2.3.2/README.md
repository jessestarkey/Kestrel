# RS-2.3.2: Forensic Analysis Tools Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with IT Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(12) (partial) |

## What Was Done

A forensic workstation sits in its own data center segment beside the evidence store, which only the security monitoring segment reaches. The workstation consumes no contract, takes no inbound connection, and detonates files in a guest with no network adapter. Probe paths confirm it reaches neither production, the data lake, nor security monitoring.

It runs The Sleuth Kit and Autopsy, Volatility 3, Plaso, YARA, and ClamAV, each named for what it examines. It reads only working copies and writes only findings, and IT Operations reimages it each quarter with a responder present. The SIP names the toolchain.

Items to confirm on a live system:
- That the workstation is built and its isolation probes fail as designed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The forensic toolchain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/forensics.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_evidence.py), with its test | Real, in this repository |
| [The segment plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), its forensics segment and isolation paths | Real, in this repository |
| The first reimage record | Notional |

## How It Was Verified

The check holds the workstation to its segment, its isolation, and its grants. The segmentation and service restriction checks confirm the segment and its isolation paths.
