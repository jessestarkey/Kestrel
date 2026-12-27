# GV-5.7.4 Condition C10: The Lapse From 2029-07-01 to 2030-01-07

> **Notional system.** KESTREL is fictional. This record shows how the program met condition C10 of the government AO's decision on IATT-2028-EXT.

| Field | Value |
|---|---|
| Condition | C10 of [the decision on IATT-2028-EXT](decision-iatt-2028-ext.md), due 2030-01-18 |
| Recorded | 2030-01-15, on the demo clock |
| Recorded by | Marcus Oyelaran, ISSM |
| Sent to | The government AO, through eMASS (Notional) |
| Status | Met, and C10 closed on 2030-01-15 |

## What Was Recorded

The interim authorization to test ended on 2029-06-30 by its own terms. The ISSM's extension request of 2029-06-18 stayed undecided until 2030-01-08, so KESTREL tested for six months on an authorization that had ended. The AO ratified that testing as within the original scope and conditions, as a lapse rather than a continuous authorization.

The [authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml) now holds three things. First, its `extended_by` entry records IATT-2028-EXT, determined on 2030-01-08, moving the end from 2029-06-30 to 2030-05-31. Second, its `lapses` entry records 2029-07-01 to 2030-01-07, ratified by that decision. Third, conditions C4 and C5 carry the AO's new terms and dates, with a comment naming their former due date of 2029-06-30.

## What Changed in the Check

From 2029-07-01 the authorization check passed C4 and C5 although both were past due. It exempted any condition due at the end date that named an extension request under review. The AO ruled that a pending request carries no condition past its date.

The [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check.py) now works in three ways. First, it fails any open condition past its date, with no exception. Second, it fails any condition that names a request as carrying it. Third, it accepts an extension only once the adjudication log shows the AO determined it, and it fails an extension decided after the end it extends unless a lapse covers every day between.

Its [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check.py) now passes the committed record and rejects 22 broken copies. Three of them rely on a pending request: C4 open past 2029-06-30 under the request, an extension the log shows only under review, and an extension the log does not hold. A fourth leaves part of the gap with no lapse recorded.

The [package check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py) follows the same rule for the ATO package. A slipped submission may be replanned only on a request the AO has determined, and its test rejects a replanning on a request still under review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml), with its extension and lapse | Real, in this repository |
| [The adjudication log](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/adjudication.yaml), with IATT-2028-EXT determined | Real, in this repository |
| [The authorization check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check.py) | Real, in this repository |
| The ISSM's notice to the AO that C10 is met, in eMASS | Notional |

## How It Was Verified

`python tools/authorization/check.py` passes the record, and `python tools/authorization/test_check.py` rejects every broken copy for the rule it breaks. The case that restores the record's form from 2029-07-01 to 2030-01-07, C4 open past its date under the pending request, is rejected with the message that a pending request carries no condition.
