# GV-5.5.1: System-Level CIA Impact Determination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [GV-5.5](https://github.com/jessestarkey/Kestrel/issues/1464) |
| Issue | [#1465](https://github.com/jessestarkey/Kestrel/issues/1465) |
| Performed by | Program Office (PMO ISSE, Jordan Ellery) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-2 (partial) and PL-10 (partial) |

## What Was Done

The CCSD stated KESTREL's levels and the rows that set them, but nothing recorded how they were determined or what departures were weighed. The PMO ISSE wrote the determination as its own record, evaluated over CCSD 1.1's 18 information types. It has three parts:
1. **The rule.** Each objective takes the highest value any information type holds for it, under CNSSI 1253, Section 3.1. The three values stay separate, since CNSSI 1253 does not adopt FIPS 200's single high-water mark.
2. **The result.** Confidentiality is High, set by row 13 alone. Integrity is High, set by rows 6, 8, 10, and 13. Availability is Moderate, set by eight rows.
3. **The departures weighed.** Raising confidentiality by aggregation, lowering integrity to the components holding the High rows, and raising availability for a total hub outage. None was made, and the record states why for each.

The SSP narrative and the SCTM called the method "CNSSI 1253's high-water mark". CNSSI 1253 says it does not adopt the high-water mark concept, so both now describe the per-objective rule instead.

A new check recomputes the three levels from the CCSD's Section 3 and holds the CCSD's Section 4, the SSP, and the OSCAL SSP to them. It also fails once the CCSD is revised past the version evaluated, until the categorization is reassessed under GV-5.5.3. Its test edits copies of the record and proves each of ten broken records is rejected.

## Artifacts

| Artifact | Kind |
|---|---|
| [The categorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/categorization.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_categorization.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check_categorization.py) | Real, in this repository |
| The categorization memorandum in eMASS | Notional |
