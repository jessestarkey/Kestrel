# GV-5.7.3 POAM-2030-025: The Check That Holds the IATT Page to Its Record

> **Notional system.** KESTREL is fictional. This record shows the closure evidence for an inspection finding that a published page could drift from the record it restates.

| Field | Value |
|---|---|
| POA&M item | POAM-2030-025, Low, owned by the Security Team |
| Finding | CRI-2030-014-F05, cyber readiness inspection CRI-2030-014 |
| Built | 2030-06-26, on the demo clock |
| Built by | Marcus Oyelaran, ISSM |
| Verified | 2030-06-27, by Priya Raman, ISSO, by inspection, the method that found the weakness |
| Sent to | Lt Col Adaeze Brennan, inspection team lead (Notional), on 2030-06-27 |
| Controls supported | CA-6 (partial) |

## The Weakness

The Interim Authorization to Test page is the first record the AO and inspectors read, and it is written by hand. Its conditions table had drifted from `tools/authorization/iatt.yaml`, which the inspection found. The table was corrected before the inspection reported, but nothing kept it from drifting again.

## What Was Built

A new check, [`check_page.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_page.py), reads the page beside the authorization record. It holds eight rules:

1. The Ends row begins with the record's end date.
2. The conditions table has one row per condition in the record, and no other.
3. An open condition's row gives the condition word for word, while a closed one may be shortened.
4. Each row names the condition's owner, or its named owner.
5. The Due cell begins with the due date, or the interim date where one is set.
6. The POA&M cell names the condition's item, or a watch, or none.
7. The Status cell matches the record, with a closed condition's closing date.
8. The planned steps table lists every step of every open condition, in order, with its owner, due date, and done date.

Its test, [`test_check_page.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check_page.py), breaks a copy of the page fifteen ways and expects each break named. The workflow runs both in the step that checks the interim authorization to test, beside `check.py`.

## How It Was Verified

Priya Raman inspected the check on 2030-06-27, from outside the work, since the ISSM built it. The ISSO ran the check on the committed page, which passed, and ran its test, which passed all fifteen cases. The ISSO then changed one step's done date on a copy of the page and confirmed the check named it. The same day, the June steps entered in the record were found on the page, each with its date and record.

Having said that, the check reads only the page's two tables and its Ends row. The prose paragraphs under the tables are still written by hand, and a sentence there can still disagree with the record. The monthly POA&M review reads them, and the inspection team may judge whether that is enough.

## Result

The check was built on 2030-06-26, and the closure evidence went to the inspection team lead on 2030-06-27, which met the second milestone. POAM-2030-025 closed the same day. Whether F05 retires on the inspection's own record is the inspection team's decision.
