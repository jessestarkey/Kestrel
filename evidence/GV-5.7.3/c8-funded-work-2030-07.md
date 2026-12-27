# GV-5.7.3 Condition C8: The Funded Work on POAM-2028-004 and POAM-2028-005 in July 2030

> **Notional system.** KESTREL is fictional. This record shows what named program staff deliver on two late POA&M items in the weeks an AO funds, and how the closure of one is verified.

| Field | Value |
|---|---|
| Condition | C8 of [the decision on ATO-2029](../GV-5.7.2/decision-ato-pkg-2030-01.md), ruling 3, due 2030-07-31 |
| Funding | [The record of 2030-06-12](c8-funding-record.md) and [its correction of 2030-07-03](c8-funding-record-correction.md) |
| Period | 2030-06-17 to 2030-07-31 |
| Filed | 2030-07-31, on the demo clock |
| Performed by | The Platform Team, with the Security Team and the Data Team |
| Verified by | Kendra Voss, ISSO, from outside the Platform Team, for POAM-2028-005's closure on 2030-07-31 |
| Result | POAM-2028-005 closed. POAM-2028-004's interface confirmations done, with its modeling waiting on the contract modification |

## Summary

The named staff delivered every funded task by 2030-07-30. POAM-2028-005's eleven Confluence findings are fixed, and the model's re-run marks each one mitigated. POAM-2028-004's funded part, the interface confirmations of the ten products, is done. Its modeling rests on the 240 unfunded hours and has not started, as the slip report of 2030-07-03 states.

## POAM-2028-005: The Eleven Confluence Findings

The eleven findings came from the Confluence threat model, TM-001. Seven had fixes waiting in stage since 2029, and four needed new work. The table records each group, who did it, and when (Notional).

| Work | By | Done |
|---|---|---|
| Moved the seven staged fixes to production under CMP Section 2, one change each, and checked each in production | Owen Pritchard, Platform Team lead | 2030-07-08 to 2030-07-17 |
| Built the log shipper that sends Confluence's file logs to Splunk, closing PLAT-1218 | Lena Marsh, Tier 0 administrator | 2030-07-23 |
| Fixed the two other findings that needed new work, with the Data Team lead confirming the attachment flows | Lena Marsh, with the Data Team lead | 2030-07-25 |
| Ran the IRP tabletop with a Confluence scenario, closing PLAT-1220 | Marcus Oyelaran, ISSM | 2030-07-16 |
| Re-ran the Confluence model against the fixes, marking each of the eleven mitigated | Jordan Ellery, PMO ISSE, on the register's engine | 2030-07-29 |
| Reviewed the re-run's risk tracking against the backlog tickets | Jordan Ellery, PMO ISSE | 2030-07-30 |

No finding went to the Risk Acceptance Process, since none stayed open. The milestone was met on 2030-07-30, a day before its date.

## POAM-2028-005: How the Closure Was Verified

Kendra Voss verified the closure on 2030-07-31 by review, the method that found the weakness. She took no part in the work, and she is not in the Platform Team that owns the item.

She read three kinds of record. First, she read each production change against its staged fix. Second, she read the re-run's result for each of the eleven backlog tickets. Third, she read the tabletop's after-action notes for PLAT-1220. She did not rely on any monthly POA&M review, since condition C14 treats a review as a restatement rather than a source.

Each of the eleven matched its fix and its re-run result. The closure therefore rests on its source records.

## POAM-2028-004: The Funded Part

The funded hours of Owen Pritchard and Lena Marsh confirmed the interfaces of all ten products by 2030-07-24. Owen Pritchard confirmed the seven platform products and GitLab, and Lena Marsh confirmed Artifactory and Dependency-Track. The confirmations read each product's interfaces as they stand in the current code, which the June 2029 gate reviews found the 2029 drafts had missed.

The PMO ISSE's 60 hours for gate reviews and the chief engineer's 16 hours were not used, since no model reached a gate. They stay reserved for the gates once the models are built.

## Limits

This record cannot close POAM-2028-004. The ten models need the 240 hours that no contract funds, and the program manager's request for a contract modification is with the contracting officer. Until the AO decides the new dates, ruling 3 keeps the ten products out of production scope in any ATO.

The records this closure rests on sit in the owning teams' registers. The threat model register holds the backlog tickets and the model's re-run, the change record holds the production changes, and the exercise register holds the tabletop. Each owning team enters its own record, and this account names what each shows.
