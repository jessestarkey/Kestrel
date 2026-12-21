# NE-2.11.2: Allowed Function Code/Command Allow-Listing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(17) (partial), SI-4(4) (partial) |

## What Was Done

The command register lists all 14 commands in the launcher manufacturer's interface control document, each with its opcode and class. Status reads, launch, and recovery commands change the flight. Parameter writes, firmware loads, and restarts are maintenance. Factory test mode and the safety interlock override are prohibited and never allowed.

Each station role is allowed a set of classes. An operational station may send status reads, launch, and recovery commands at any time, and maintenance commands only in the weekly window. A spare station may send status reads only, until a change promotes it. Each role has its own block of every site's stations zone. CMP Section 8 records the allow-list as a table.

One command, the wind limit query added in firmware 4.2, is under tuning. It is allowed and alerted until the first quarterly review decides it. The manufacturer's document is filed beside this record as a delivery.

Items to confirm on a live system:
- That the opcodes in the register match the delivered document's revision C, by Fleet Operations' review against the document.

## Artifacts

| Artifact | Kind |
|---|---|
| [The command register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-commands.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_commands.py), with its test | Real, in this repository |
| [The CMP, Section 8](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation), command inspection | Real, in this repository |
| [The launcher manufacturer's delivery](delivery-command-icd.md) | Notional |

## How It Was Verified

- The command check confirms every opcode and application name is unique and within PAN-OS's 31-character limit, and that each command has a known class.
- It confirms no role is allowed a maintenance or prohibited command outside the window, and each role's block fits its stations zone.
- Its test rejects 21 broken registers, among them a role allowed maintenance at all times and a prohibited command left under tuning.
