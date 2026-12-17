# GV-3.2.4: CUI Protection Requirements for External Systems

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (supply chain lead) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-17 (full) |

## What Was Done

Nine parties hold KESTREL's CUI on their own systems: the performer, the aircraft manufacturer, both payload vendors, the penetration testing provider, and four subcontractors. Each contract carries DFARS 252.204-7012 and KESTREL's clause on CUI held on external systems. Each holder was verified before any CUI was shared, through its NIST SP 800-171 assessment in SPRS and its current CMMC Level 2 certificate.

KESTREL holds them to NIST SP 800-171 Revision 2, not Revision 3. DFARS 252.204-7012 requires the revision in effect at solicitation or as the contracting officer authorizes, and Class Deviation 2024-O0013 directs the alternate clause naming Revision 2. Payload Vendor B received no KESTREL CUI until its certificate was on file in December 2027.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contract Security Register](https://github.com/jessestarkey/Kestrel/wiki/Contract-Security-Register), generated from [`clauses.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/clauses.yaml) and [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml) | Real, in this repository |
| [The contract check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/wiki.py) | Real, in this repository |
| [The Supply Chain Risk Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 3 | Real, in this repository |
| Each holder's SPRS record and CMMC certificate | Notional |

## How It Was Verified

- The check fails when a holder was assessed against a revision other than the one the library names, or its assessment is more than three years old.
- It fails on an expired certificate, a Level 1 holder, an affirmation older than a year, or CUI shared before verification or before the certificate.
- The deviation was confirmed from published legal summaries of it, the latest dated May 2025. Its current status is a confirm item for the contracting officer.
