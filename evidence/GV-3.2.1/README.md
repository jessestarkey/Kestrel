# GV-3.2.1: Standard Security Clause Library

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead), with the contracting officer and program counsel |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-4 (partial), SA-9 (partial), SR-5 (partial), SR-8 (full), SA-4(1) (full), SA-4(2) (full), SA-4(5) (full), SA-4(9) (full), SA-4(10) (full), SA-9(2) (full), SA-15(3) (full), SA-16 (full), SA-21 (full) |

## What Was Done

The supply chain lead built the clause library: 49 clauses in ten sets, each marked for flow-down or not. Fourteen are regulatory clauses, cited by number, title, and date. The other 35 are KESTREL clauses, among them the four the contracting table marked as new: path diversity, onboard trusted execution support, AI red team scope, and the CSSP containment role.

The library corrects one rule in the SCRM plan's draft. DFARS 252.204-7021 now follows CUI rather than tier, since a commercial product that holds no KESTREL CUI is outside the CMMC requirement. This matches the contracting table, which already placed the clause only on the three contracts holding CUI. The personnel set carries the identity outcomes' terms for the performer: sponsorship and identity proofing through the Trusted Associate Sponsorship System before an account is enabled, and a signed daily personnel extract by 05:00 with a termination event within 4 hours of a separation.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contract Security Register](https://github.com/jessestarkey/Kestrel/wiki/Contract-Security-Register), generated from [`clauses.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/clauses.yaml) and [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml) | Real, in this repository |
| [The contract check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/wiki.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 3 | Real, in this repository |
| The full text of each KESTREL clause, held in Confluence | Notional |

## How It Was Verified

- Each regulatory clause number, title, and date was checked against acquisition.gov or the eCFR text of 48 CFR part 252 in December 2026.
- The check fails when the contracting table names a clause the library lacks, or a regulatory clause has no published date.
- It fails when a headline clause of a set a contract carries is missing from the table, such as DFARS 252.239-7010 for a cloud contract.
