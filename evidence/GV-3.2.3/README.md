# GV-3.2.3: Contract Security Compliance Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-9 (partial), SR-8 (full) |

## What Was Done

The supply chain lead held the first yearly compliance review of every executed contract in one sweep, so no contract's anniversary falls between reviews. The review collected the SPRS and CMMC affirmations, the SBOMs and disclosure notices each contract requires, and any compromise notices.

Twenty-six contracts met their obligations. Infoblox did not, since its SBOMs carry no component hashes as the SBOM clause requires. That non-performance is recorded against the existing supplier register finding SCRM-11 rather than as a second finding. The next sweep is due within the year.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contract Security Register](https://github.com/jessestarkey/Kestrel/wiki/Contract-Security-Register), generated from [`clauses.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/clauses.yaml) and [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml) | Real, in this repository |
| [The contract check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/wiki.py) | Real, in this repository |
| [The Supplier Register](https://github.com/jessestarkey/Kestrel/wiki/Supplier-Register), with finding SCRM-11 | Real, in this repository |
| Each supplier's attestations and notices, held in Confluence | Notional |

## How It Was Verified

- The check fails when an executed contract has no review, a review falls before award, or the next review is more than a year out or past.
- It fails when a review records a finding the supplier register does not hold for that supplier.
