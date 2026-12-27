# GV-3.1.1: Vendor Security Questionnaire/Assessment Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-02, on the demo clock |
| Story | [GV-3.1](https://github.com/jessestarkey/Kestrel/issues/1394) |
| Issue | [#1395](https://github.com/jessestarkey/Kestrel/issues/1395) |
| Performed by | Program Office (supply chain lead), with the SCRM team |
| Approved by | Configuration Control Board |
| Controls supported | SR-6 (partial) |

## What Was Done

The questionnaire and its process are set in Section 2 of the Supply Chain Risk Management Plan. It asks about ownership and foreign influence, key suppliers, the NIST SP 800-171 score and CMMC status, development and delivery practice, disclosure and incident reporting, and support. A CMMC certificate, a SOC 2 Type II report, or an ISO/IEC 27001 certificate can answer the practice questions, but never the ownership questions. The supply chain lead reviews each response, and the SCRM team decides to proceed, proceed with conditions, or not award.

Every contract in the Security Implementation Plan now has a supplier in the register or a recorded reason it is relied on another way. Each of the 28 awarded suppliers was assessed, its SPRS score checked, and its FAR 52.204-25 and 52.204-30 exclusion check done before its award. Four suppliers awarded with conditions have each condition's owner, due date, and state recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Supplier Register](https://github.com/jessestarkey/Kestrel/wiki/Supplier-Register), generated from [suppliers.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check.py) | Real, in this repository |
| [Decision CCB-2027-071](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each supplier's questionnaire response, SPRS record, and exclusion check, held in Confluence | Notional |

## How It Was Verified

- The check rejects an award dated before the supplier's first assessment, an award with no SPRS check, and an award under a do-not-award decision.
- It rejects a contract no supplier or exclusion holds, and an open condition past its due date.
