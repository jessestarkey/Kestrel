# NE-2.8.1: Command Uplink Authentication and Encryption (CCSDS SDLS)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [NE-2.8](https://github.com/jessestarkey/Kestrel/issues/413) |
| Issue | [#414](https://github.com/jessestarkey/Kestrel/issues/414) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-154](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3(1) (partial), SC-8 (partial), SC-8(1) (partial), SC-40 (partial), AC-18(1) (partial) |
| Revised | 2030-06-10, by Kendra Voss, ISSO. AC-18(1) (partial) was added to Controls supported under POAM-2030-008, since the SCTM names this outcome as the holder of that control and the uplink is authenticated and encrypted wireless. The work and its date above are unchanged |

## What Was Done

The datalink register now records how the command uplink is protected. CCSDS SDLS does not apply to an aircraft datalink, so the stations' datalink crypto modules provide the same protection. Every uplink frame is encrypted with AES-256-GCM under a traffic key that only the aircraft and KESTREL's stations hold. A valid tag therefore proves the command came from a keyed KESTREL station and was not altered.

The uplink refuses replays outright. Each frame carries a 64-bit counter bound into its tag, and the aircraft accepts a frame only above the highest counter it has seen in the current key epoch. A new traffic key starts a new epoch, so a station holding a superseded key is refused. The keys are symmetric and generated in the nShield HSMs under the datalink card set. KMP Section 3 now states these rules.

Five bench cases prove the uplink on the spare aircraft, the spare station, and the simulator. They cover a valid command, a replayed frame, a flipped bit, a superseded key, and a search for plaintext. The module manufacturer delivered the frame protection specification the register follows, filed beside this record.

Items to confirm on a live system:
- Each bench case's result on the spares bench, recorded in the register's result field.
- The module's CMVP certificate number and validated firmware version, recorded in the module inventory at procurement.

## Artifacts

| Artifact | Kind |
|---|---|
| [The datalink register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/datalinks.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_datalinks.py), with its test | Real, in this repository |
| [KMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management), datalink keys | Real, in this repository |
| [The CMP, Section 8](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation), datalinks | Real, in this repository |
| [The module manufacturer's delivery](delivery-datalink-crypto.md) | Notional |
| The bench results on the spare aircraft and station | Notional, would exist in a live system |

## How It Was Verified

- The datalink check confirms the module is a Level 3 module in the inventory, every algorithm is in the CNSA suite, and the uplink is a zone model rule carrying F1.
- It confirms the uplink's replay window is zero, both key classes appear in KMP Section 3, and the security world has the datalink card set.
- Its test rejects 18 broken registers, among them an algorithm outside CNSA, an uplink accepting replays, and a bench without a replay case.
