# RS-2.3.4: Compliance and Legal Requirements

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with program counsel |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-10 (partial) |

## What Was Done

IRP Section 4 sets four retention classes, from one year for low-severity captures to three years for high-severity and DC3-reported ones, and custody records for the life of the system. The lock's default covers the longest class.

Program counsel, the PSO, or the government AO may place a legal hold on any of four triggers. The ISSM applies it as evidence custodian, and only program counsel releases it, with the AO's concurrence. Every custody entry names an authenticated actor, and release is approved by program counsel with the PSO.

Items to confirm on a live system:
- That program counsel confirms the retention classes and legal hold triggers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The IRP](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Section 4 | Real, in this repository |
| [The evidence store register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/evidence-store.yaml), its retention and legal hold | Real, in this repository |

## How It Was Verified

The check holds the IRP's retention table and legal hold triggers to the register and fails a retention class the IRP does not state.
