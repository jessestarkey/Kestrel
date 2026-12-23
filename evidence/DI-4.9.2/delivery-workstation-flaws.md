# Delivery: Payload processing workstation's known flaws

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real notice from Payload Vendor A would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | Payload Vendor A, under its support agreement |
| Delivered | A notice listing the known flaws in the processing workstation's certified image that the vendor will not fix, with the exploit captures it holds for each (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations, with the Security Team |
| Unblocks | DI-4.9.2 and DI-4.9.1 |

## What Was Delivered

The vendor listed three flaws in the workstation's certified image, each of which it will not fix because the fix would void its software certification. PVA-2028-01 is remote code execution in the operating system's file sharing service. PVA-2028-02 is privilege escalation through the conversion software's update listener. PVA-2028-03 is a weak SSH key exchange in the operating system's bundled server. For each flaw the vendor supplied a packet capture of its exploit against the certified image, which Fleet Operations replays on the bench.

The Security Team matched each flaw to the Palo Alto Threat Prevention signatures that detect its exploit, and recorded their threat IDs in `infra/vpmp/unpatchable.yaml`. Two signatures cover the first flaw, since its exploit has two known variants.

## What It Allows KESTREL to Build

- The pinned threat IDs in the virtual patching rule set the ground-segment root builds (DI-4.9.2).
- The exploit replay step of the pattern's validation on the spare station (DI-4.9.1).

## Limits and Open Terms

- A signature exists only for a flaw Palo Alto has analyzed. A new flaw the vendor reports waits for content, and the zone's isolation is its only control until then.
- The replacement workstation was accepted on 2028-12-19, so the notice is kept only for the pattern and for a future connection the AO would have to approve.
