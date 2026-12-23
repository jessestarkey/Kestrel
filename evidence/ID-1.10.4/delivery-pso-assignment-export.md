# Delivery: Quarterly Badge Assignment Export from the PSO

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the PSO would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO, for the physical access control systems at the mission data center and both operating sites |
| Delivered | A quarterly export of every badge holding a KESTREL area, by site, with the DoD ID number, the areas, and the card's status (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team |
| Unblocks | ID-1.10.4 |

## What Was Delivered

The PSO agreed to export each site's KESTREL assignments in the first week of each quarter. Each export lists every badge that holds at least one KESTREL area, including badges whose card is suspended, so the reconciliation sees what the badge office still holds. The PSO attaches the exports to the quarterly reconciliation request in the service desk, signed with its DoD PKI certificate.

## What It Allows KESTREL to Build

- The reconciliation script `infra/identity/pacs_reconcile.py` and the reconciliation section of `infra/identity/pacs.yaml` (ID-1.10.4).

## Limits and Open Terms

- The export is a snapshot on the day it is taken, so a removal made after it shows in the next quarter's run.
- The card status values are the PSO's, and the script treats revoked, expired, and suspended cards as holding nothing. That mapping is confirmed against the first export.
