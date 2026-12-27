# GV-3.1.2: Vendor Risk Tiering and Periodic Reassessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-02, on the demo clock |
| Story | [GV-3.1](https://github.com/jessestarkey/Kestrel/issues/1394) |
| Issue | [#1396](https://github.com/jessestarkey/Kestrel/issues/1396) |
| Performed by | Program Office (supply chain lead), with the SCRM team |
| Approved by | Configuration Control Board |
| Controls supported | SR-6 (partial), PM-30(1) (partial) |

## What Was Done

Each supplier's reach is recorded, and its tier follows from it. Reaching the fleet, mission data, or keys, or building what does, puts a supplier in Tier 1, reassessed every year. Holding security configuration, telemetry, or backups, or carrying encrypted traffic, puts it in Tier 2, and reaching no KESTREL data puts it in Tier 3. Both are reassessed every three years. The board added carried encrypted traffic to Tier 2's criteria, since the circuit carriers were already named there.

Seventeen suppliers are in Tier 1. Ownership is recorded as a tiering input, including Palo Alto Networks' acquisition of CyberArk and Mitsubishi Electric's of Nozomi Networks. An annual review of the whole register is on the board, due 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Supplier Register](https://github.com/jessestarkey/Kestrel/wiki/Supplier-Register), generated from [suppliers.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan, draft 0.4](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 2 | Real, in this repository |
| [The recurring review cycle](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| [Decision CCB-2027-071](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The check derives each tier from the supplier's reach, and rejects a tier below it and a reach value it does not know.
- It rejects a Tier 1 reassessment more than a year after the last assessment, and any reassessment date that has passed.
