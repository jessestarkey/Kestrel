# CO-3.1.4: Internal Audit Charter Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-3.1](https://github.com/jessestarkey/Kestrel/issues/1593) |
| Issue | [#1597](https://github.com/jessestarkey/Kestrel/issues/1597) |
| Performed by | The parent organization's internal review office, with Dana Whitfield, program manager |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The charter of 2030-02-12 sets its own yearly review, and within 30 days of a change of mandate, organization, or authorization framework. The first review falls due on 2031-02-12 and checks the independence of the reporting line first. No change of mandate, organization, or framework has triggered an earlier review.

The register records the next review date from the charter, so a charter revised without it fails the check.

## Artifacts

| Artifact | Kind |
|---|---|
| [The internal audit charter](../CO-3.1.1/delivery-internal-audit-charter.md), its review section | Notional, delivered by the office and filed unchanged |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails a charter entry whose next review differs from the filed charter.
