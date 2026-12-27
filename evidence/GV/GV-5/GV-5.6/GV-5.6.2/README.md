# GV-5.6.2: ISA/MOU/MOA Development and Signatory Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-30, on the demo clock |
| Story | [GV-5.6](https://github.com/jessestarkey/Kestrel/issues/1468) |
| Issue | [#1470](https://github.com/jessestarkey/Kestrel/issues/1470) |
| Performed by | Program Office |
| Approved by | Configuration Control Board |
| Controls supported | CA-3 (full) |

## What Was Done

Seven agreements were signed on 2027-12-30, each by the program manager, with the AO's concurrence, and by an official empowered to bind the other party. Each includes terms for reporting a compromise and for a lapsed authorization. The signed copies are filed in Confluence and recorded in eMASS.

The memoranda of agreement with the two partner nations are drafted, owned by the Program Office with the foreign disclosure officer, and needed by 2028-06-10. Until each is signed, that partner's root certificate stays out of the edge's trust store, so its users cannot sign in.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Interconnection Agreement Register](https://github.com/jessestarkey/Kestrel/wiki/Interconnection-Agreement-Register), generated from [agreements.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/test_check.py) | Real, in this repository |
| [Decision CCB-2027-070](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The seven signed agreements and the two draft memoranda | Notional, would exist in a live system |
| Each agreement's eMASS record | Notional, would exist in a live system |

## How It Was Verified

- The check confirms each signed agreement has signatories from both sides and a signing date on or before the clock.
- It confirms each drafted agreement has an owner, a needed-by date, and a gate keeping its exchange shut.
