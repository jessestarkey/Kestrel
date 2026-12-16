# DA-1.9.2: Data Retention and Disposition Schedule Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team lead |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12 (partial) |

## What Was Done

Each of the CCSD's 18 information types has one or more record classes, 25 in all. Each class names its period, its disposition method, and its governing schedule. Eleven follow NARA GRS 3.1 and 3.2 items, checked against Transmittals 30 and 33. Seven follow the parent component's schedule, five point to another plan, and two are not records.

Writing the schedule against the GRS corrected two periods in the draft. Identity records now run 6 years after the account ends, as GRS 3.2 item 031 requires, rather than 3. Code and configuration now run 5 years after retirement, as GRS 3.1 item 030 requires.

Every method that sanitizes media names its NIST SP 800-88 Rev. 2 method, Purge or Destroy, with a certificate. Mission data waits on the component records officer's confirmation of its schedule items, and none is disposed of until then.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Section 5, retention and disposition tables | Real, in this repository |
| [The DMP file](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/dmp.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/test_check.py) | Real, in this repository |
| The component records officer's confirmation | Notional, pending |

## How It Was Verified

- The check fails on a missing CCSD type or a name the CCSD does not use, a GRS item with the wrong disposition authority, or a period shorter than the item sets. Its test proves each.
- It fails when the evidence repository's retention cites a GRS item differently from the schedule.
