# Delivery: Launch and recovery command interface control document

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the launch and recovery equipment's manufacturer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The launch and recovery equipment manufacturer |
| Delivered | The command interface control document, revision C, covering controller firmware 4.2 (notional) |
| Delivery date | DATE-PENDING |
| Received by | Fleet Operations |
| Unblocks | NE-2.11.1, NE-2.11.2, NE-2.11.3 |

## What Was Delivered

The document defines the protocol between a station and the launcher's controller. Each frame opens with a four-byte header and a version byte, followed by a two-byte opcode. It lists 14 opcodes in five groups: status reads, launch, recovery, maintenance, and two factory commands that are never used in service. Firmware 4.2 added one opcode, a wind limit query. The document also gives the protocol's TCP port and the safe state the launcher enters when a session drops.

## What It Allows KESTREL to Build

- The command register, `infra/network/ot-commands.yaml`, with one entry per opcode (NE-2.11.2).
- The custom App-IDs the ground segment root builds from it, and the C2 rules (NE-2.11.1 and NE-2.11.3).
- The Guardian sensors' decoder for the protocol (DI-1.2.2).

## Limits and Open Terms

- The document covers firmware 4.2. A later firmware may add opcodes, which arrive under tuning until a review decides them.
- An opcode the document omits would be seen as the protocol's parent, not as a command. The Guardian sensors raise a new function code, which is how such an opcode is found.
