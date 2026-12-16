# DA-3.13.1: KMP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.13](https://github.com/jessestarkey/Kestrel/issues/1068) |
| Issue | [#1069](https://github.com/jessestarkey/Kestrel/issues/1069) |
| Performed by | Platform Team's Tier 0 administrators, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-1 (partial) |

## What Was Done

The Tier 0 administrators brought the KMP from draft 0.14 to version 1.0, with Fleet Operations writing the datalink key procedures. The draft already covered the approved algorithms, the key tiers, generation, storage, rotation, escrow, renewal, and the CNSA 2.0 inventory. This batch added what the remaining Phase 1 outcomes needed:
- Section 2: vault deletion protection and recovery, including the role assignments a recovered vault loses
- Section 4: certificate monitoring, the revocation cases, publication periods, and runbook, SHA-384 signing, and the limit of cached revocation lists
- Section 5: the separation register, the Key Vault and HSM and AD CS role holders, the card holder rule, the escape hatches policy closes, key access monitoring, and vault threat monitoring

Each section names the registers, policies, and detections that carry it out, and the check that tests each register against the plan. The CNSA 2.0 transition sequence stays a Phase 2 addition by the PMO ISSE.

## Artifacts

| Artifact | Kind |
|---|---|
| [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan) | Real, in this repository |
| [The Certificate Revocation runbook](https://github.com/jessestarkey/Kestrel/wiki/Certificate-Revocation) | Real, in this repository |
| The plan as published in Confluence | Notional |
