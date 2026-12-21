# NE-1.8.1: Wireless Access Policy and Authorization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-18 (partial), AC-18(3) (partial) |

## What Was Done

The wireless register now lists every kind of wireless and whether KESTREL permits it. The command and payload datalinks are the only permitted kind, with their configuration and connection requirements, and they match the links in the datalink register. Wireless LANs, Bluetooth and other embedded radios, cellular, and point-to-point links are prohibited. Each prohibited kind says what a future request must meet, and a wireless LAN must use WPA3-Enterprise with EAP-TLS.

The register also records the radios of every component class, from servers and privileged access workstations to each OT device class. Each class either carries no radio or names the baseline that disables it. Only the aircraft and the ground data terminals keep a radio, and only the datalink. CMP Section 9 states the policy, and a change to it goes through CMP Section 2.

Items to confirm on a live system:
- That no workstation or station in service shows an enabled Wi-Fi or Bluetooth adapter, read from Configuration Manager and the station image.

## Artifacts

| Artifact | Kind |
|---|---|
| [The wireless register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/wireless.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_wireless.py), with its test | Real, in this repository |
| [The CMP, Section 9](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#9-network-access-control), wireless | Real, in this repository |

## How It Was Verified

- The wireless check confirms every kind of wireless is addressed, the permitted datalinks match the datalink register, and a future wireless LAN must use WPA3-Enterprise with EAP-TLS.
- It confirms every OT and on-premises component class records its radios, and that only a permitted kind keeps one.
- Its test rejects 21 broken registers, among them a permitted wireless LAN, a radio left on, and a class with no record.
