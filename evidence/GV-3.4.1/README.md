# GV-3.4.1: Trusted Supplier and Authorized Reseller Sourcing Requirements

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-11 (full), SR-5 (partial) |

## What Was Done

The supply chain lead wrote the sourcing requirement for each of the ten hardware manufacturers, using the provenance evidence they delivered. Each names its channels: the manufacturer, a named authorized reseller with its authorization's end date, or the aircraft manufacturer's depot exchange. Each delivered its authorization statement and its firmware evidence, and the three fleet suppliers delivered component bills of materials.

Every supported component class now maps to a source, with one exception. The KVM hosts and the Veeam repository servers were bought with no hardware supplier in the register, which is open as finding SCRM-17. An exception path for sole-source and obsolete parts is set in the SCRM plan, and no exception is open.

## Artifacts

| Artifact | Kind |
|---|---|
| [`sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/test_check.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 5 | Real, in this repository |
| [The manufacturer provenance delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-3.4.1/delivery-manufacturer-provenance.md) | Notional |
| Each manufacturer's authorization statement and reseller letters, held in Confluence | Notional |

## How It Was Verified

- The check fails when a hardware contract's supplier has no sourcing requirement, or a source's contract lacks the hardware clause set.
- It fails on a lapsed reseller authorization, missing firmware evidence, or a fleet supplier with no component bill of materials.
- It fails when a supported component class has no source or gap, or an exception lacks heightened inspection. Its test rejects 15 broken records.
