# CO-3.1.1: Internal Audit Charter and Scope Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-3.1](https://github.com/jessestarkey/Kestrel/issues/1593) |
| Issue | [#1594](https://github.com/jessestarkey/Kestrel/issues/1594) |
| Performed by | The parent organization's internal review office, with Dana Whitfield, program manager |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-14 |

## What Was Done

The internal review office issued the KESTREL Internal Audit Charter 1.0 on 2030-02-12. Its head of internal review approved it, and the program manager agreed it the same day, and the office reports outside the program manager's reporting line.

The charter covers the 20 registered governing documents and the procedures beneath them. It sets 10 business days' notice, 15 business days for management responses, and 5 business days for a High finding to reach the AO, with its next review due on 2031-02-12 under CO-3.1.4.

## Artifacts

| Artifact | Kind |
|---|---|
| [The internal audit charter](delivery-internal-audit-charter.md), with [its data](delivery-internal-audit-charter.yaml) | Notional, delivered by the office and filed unchanged |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails a charter whose reporting line sits inside the program, or whose version and next review differ from the filed charter.
