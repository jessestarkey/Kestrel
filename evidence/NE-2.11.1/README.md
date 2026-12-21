# NE-2.11.1: Protocol-Aware DPI Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(17) (partial), SC-7(18) (partial) |

## What Was Done

The ground segment root now builds the launch and recovery protocol as custom App-IDs. One application identifies a session by its open and keepalive frame, and each command is its own child application, matched on its opcode. Each conduit C2 rule names these applications, so the firewall judges every command rather than an address and port.

Each inspection point's failure disposition was decided with the operations lead and recorded in the command register and CMP Section 8. C2 fails open. Overflowing traffic is labelled unknown-tcp, and a fallback rule admits it only from operational stations to the launcher's port. The conduit to the data center fails closed, since no control traffic is legitimate there. C1 is not inspected, because the stations encrypt it before the firewall sees it.

The root also builds the maintenance window as a schedule. The brokered maintenance rule on C5 had named that schedule since NE-1.6, but the root never applied it, so the rule ran at all hours. It now runs only inside the window.

Items to confirm on a live system:
- The App-ID category and subcategory PAN-OS accepts for the custom applications, set as business systems and ICS protocols.
- That the ground segment template forwards segments exceeding the App-ID queue, which the root does not manage.
- That each custom signature identifies its command on the spares bench firewall, using captured bench traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The command register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-commands.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_commands.py), with its test | Real, in this repository |
| [The ground segment root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/ground-segment), with its tests | Real, in this repository |
| [The OT zone model](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml), with the maintenance window schedule | Real, in this repository |
| [The CMP, Sections 8 and 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| The rules pushed to the spares bench firewall | Notional, would exist in a live system |

## How It Was Verified

- The OpenTofu tests confirm one custom application per command, each a child of the protocol, matched on its header and opcode.
- They confirm the fallback rule admits only unknown-tcp from operational stations on the launcher's port, and brokered maintenance runs only in the window.
- The command check confirms each inspection point records its disposition and who decided it, and that a fail-open point names its fallback and compensating detections.
