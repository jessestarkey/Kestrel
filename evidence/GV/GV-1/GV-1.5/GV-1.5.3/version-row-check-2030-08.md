# GV-1.5.3 Version Row Check: The Policy Check Compares Version Rows With the Decision Log

> **Notional system.** KESTREL is fictional. This record shows what a program's record of a new check holds.

| Field | Value |
|---|---|
| Item | POAM-2030-019 milestone 5, from IA-2030-01-02 of the internal audit |
| In force | 2030-08-21, on the demo clock |
| Built by | Jordan Ellery, PMO ISSE |
| Reviewed by | Marcus Oyelaran, ISSM |
| Check | [`tools/policy/check.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), rule (11), with its test in `tools/policy/test_check.py` |

## What the Rule Holds

The rule reads every page the board approves, both standard pages and listed procedures. Each history row dated on or after 2030-05-12 must cite a decision that is in the log and dated no later than the row.

A row may rest on a decision that only records a change. In that case, a later or same-day row must cite a decision that approves it and names its version. That is the gap CCB-2027-202 left, which the audit found.

The start date of 2030-05-12 is the date of CCB-2027-202. Rows before it were read by hand in the June reconciliation, and the rule does not reach back past it.

## What the Test Shows

The test breaks a copy of the log three ways. It removes a cited decision, turns CCB-2027-207 into a recorded decision, and dates CCB-2027-207 after the rows that cite it. The check rejects each copy, and passes the committed log and pages.

## Limit

The rule finds a version in an approving decision's text by its number alone. It cannot tell whether the decision approves that version or only mentions it. CCB-2027-204 approves CP 1.5 and mentions CP 1.6 in passing, so it alone would satisfy the rule for CP 1.6. The ISSM's monthly reconciliation still reads each version by hand, and so catches what the match lets through.

## Result

The ISSM's reconciliation keeps running beside the rule. POAM-2030-019's last milestone is met on 2030-08-21.
