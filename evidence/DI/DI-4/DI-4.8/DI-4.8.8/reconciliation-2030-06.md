# DI-4.8.8 June 2030 Reconciliation: The Directive Register From April 2028

> **Notional system.** KESTREL is fictional. This record shows what a reconciliation of a directive register against the notices issued holds. The notice numbers, titles, and dates are invented, under the register's own notional numbering.

| Field | Value |
|---|---|
| Answers | POAM-2030-024, both milestones of 2030-06-28, from CRI-2030-014-F03 |
| Performed | 2030-06-26, on the demo clock |
| Performed by | Kendra Voss, ISSO, for the Security Team, with each owning team for applicability |
| Reported to | Marcus Oyelaran, ISSM |
| Sent to | Lt Col Adaeze Brennan, inspection team lead, on 2030-06-27 |
| Procedure | [VPMP Section 6](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan) |

## What Was Reconciled

The ISSO read every IAVM notice and tasking order the CSSP relayed from April 2028 to June 2030, from the CSSP's notice archive and the SEC tickets each one opened. Each is now an entry in [`directives.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/directives.yaml), including each notice that touches nothing KESTREL runs. The register held three entries before, and it now holds 70.

| Kind | Compliant | Not applicable | Open |
|---|---|---|---|
| IAVA | 26 | 5 | 1 |
| IAVB | 17 | 0 | 1 |
| IAVT | 0 | 13 | 0 |
| Tasking order | 3 | 1 | 0 |

ACAS mapped each notice to the hosts it affects, and the owning teams added the devices ACAS cannot scan. Each compliant entry was met on or before its compliance date, as the patch records and the following week's scan show. Each not applicable entry records why, either a product KESTREL does not run or a fixed release KESTREL already ran.

## Why the Register Stopped

The register stopped because each notice was worked in its SEC ticket and never entered here. The patch work itself went on through the monthly rings, so no directive was missed in practice. However, the register is the record VPMP Section 6 names, and without it the program could not show directive compliance. The ISSO now enters each notice the day its ticket opens.

## The Two Open Directives

Two directives received in June remain open, each inside its compliance date. 2030-A-0006 is the June Windows cumulative update, due 2030-07-16. 2030-B-0004 is a RHEL 9 package errata notice, due 2030-07-30.

## The Check

`check_records.py` now fails any calendar month, from the first entry's month to the month before the clock's, that has no directive received in it (rule 6). IAVM notices issue every month, so an empty month means the register missed one. Its test rejects a register whose February 2028 entry moved to January, which leaves February empty.

## Result

Both milestones of POAM-2030-024 are met on or before their date of 2030-06-28. The ISSM sent this record, the register, and the check to the inspection team lead on 2030-06-27. The inspection team decides whether CRI-2030-014-F03 closes, and its answer is not yet recorded.
