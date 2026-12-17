# DI-2.4.1: Maintenance Procedures Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-2.4](https://github.com/jessestarkey/Kestrel/issues/214) |
| Issue | [#215](https://github.com/jessestarkey/Kestrel/issues/215) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-1 (partial) |

## What Was Done

CMP Section 14 now holds KESTREL's maintenance procedures in full. It covers the record, scheduling and approval, who may do the work, tools and media, off-site repair, the post-maintenance check, and support and spares. Each procedure points to the register that carries it out, so the plan and the records cannot drift.

The procedures cover the data center and the alternate site now, and the fleet from Phase 3 inside Fleet Operations' weekly windows. IT Operations owns them and reviews them each year. Supplier remote sessions stay under Access Process for Third-Party Support rather than a maintenance record.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP Section 14](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#14-maintenance) | Real, in this repository |
| [The maintenance registers](https://github.com/jessestarkey/Kestrel/tree/main/infra/maintenance), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/check.py) | Real, in this repository |

## How It Was Verified

The CMP's generated tables match its register, and the maintenance check passes against the registers Section 14 names.
