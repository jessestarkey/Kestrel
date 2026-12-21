# RC-3.5.1: Manual Operational Procedure Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RC-3.5](https://github.com/jessestarkey/Kestrel/issues/1335) |
| Issue | [#1336](https://github.com/jessestarkey/Kestrel/issues/1336) |
| Performed by | Fleet Operations, with the mission teams |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2(5) |

## What Was Done

The fallback register holds a written procedure for each of the six mission processes the CP's Section 5 names. The people who perform each process wrote it, such as Fleet Operations' operations lead for flying and the ML Team lead for retraining. Each procedure has four parts beyond its steps.

First, it names the inputs captured by hand, such as each sortie's times and deviations or each storage module's serial and hours. Second, it names the approval that stands in for an automated one, such as the shift lead's signature on a manual flight plan. Third, it states how long the mode can last and what limits it, such as the storage modules filling after about 72 hours. Fourth, it gives the reconciliation and its order, so the hand record rejoins the system of record.

Every procedure is printed with the CP, so it can be read with every system down. The CP's Section 5 gains a table of each mode's limit, hand inputs, and stand-in approval. Its existing fallback table stays the one the business impact analysis check reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fallback register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/fallback.yaml), processes section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check_fallback.py), with its test | Real, in this repository |
| [CP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#5-restoration-testing-and-manualdegraded-mode-fallback) | Real, in this repository |
| The printed procedures kept with each copy of the CP | Notional |

## How It Was Verified

- The check confirms every process names its author, hand inputs, stand-in approvals, limit, reconciliation, and steps, and that every fallback in the business impact analysis has a procedure.
- It confirms both of the CP's Section 5 tables match the register, row for row.
- The business impact analysis check still passes against the CP's fallback table.
