# GV-5.5.2: Categorization Documentation and AO Concurrence

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [GV-5.5](https://github.com/jessestarkey/Kestrel/issues/1464) |
| Issue | [#1466](https://github.com/jessestarkey/Kestrel/issues/1466) |
| Performed by | Program Office (PMO ISSE, Jordan Ellery) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-2 (partial) |

## What Was Done

The SSP's Section 3 carries the categorization from the CCSD, with its rationale and the AO's concurrence date. That date, 2026-08-28, covered CCSD 0.1, which had 17 information types. CCSD 1.1 added row 18, service desk records, and nothing showed the AO had concurred in a categorization over 18 rows.

The PMO ISSE traced the gap to the AO's approval of CCSD 1.1 on 2027-10-16. Section 4 of that version carried the categorization over rows 1 to 18 unchanged, since row 18 is Moderate, Moderate, Low and moves no level. The categorization record now lists both concurrences, each with the CCSD version and row count it covered.

The check enforces the order GV-5.5.2 requires. The first concurrence must come before the baseline was selected on 2026-10-02, and match the date the CCSD records. Each concurrence must name a CCSD version that existed by then, and none may postdate the demo clock. The latest must cover the version and rows evaluated, so a revision that adds a type needs a new concurrence before the check passes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The categorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/categorization.yaml), with its concurrence history | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_categorization.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check_categorization.py) | Real, in this repository |
| [The SSP's Section 3](https://github.com/jessestarkey/Kestrel/blob/main/docs/06-ssp/index.md), carried from the CCSD | Real, in this repository |
| The AO's concurrence memorandum of 2026-08-28, and the CCSD 1.1 approval, in eMASS | Notional |
