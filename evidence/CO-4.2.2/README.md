# CO-4.2.2: PIA Execution and Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Privacy officer, with program legal counsel and the data stewards |
| Approved by | The DoD component privacy office, on DD Form 2930, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-8 (partial), PT-2 (partial), PT-3 (partial), PT-7 (full) |

## What Was Done

The privacy officer completed KESTREL's Privacy Impact Assessment in Phase 1, before the user and service desk records and the prior collection imagery arrive. It covers five collections, exactly those the privacy charter lists. For each, it records the CCSD row, the elements and sources, the purpose, whether records are retrieved by identifier, the system of records notice, who receives them, and the retention the DMP sets. Program legal counsel's written finding confirms the authority for each collection (Notional).

The assessment found six privacy risks and records the mitigation selected against each. None is accepted unmitigated, so no risk acceptance or POA&M item arises. The DoD component privacy office reviewed and signed the form, and named the system of records notice for the records retrieved by identifier.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Privacy Impact Assessment](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Impact-Assessment), Section 2, generated from [`pia.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/pia.yaml) by [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/wiki.py) | Real, in this repository |
| [The assessment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check.py) | Real, in this repository |
| [The component privacy office delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/CO-4.2.1/delivery-component-privacy-office.md) | Notional, labelled as such |
| The signed DD Form 2930 and counsel's authority finding | Notional, would exist in a live system |

## How It Was Verified

- The check fails if the collections differ from the privacy charter's, or if a collection names a CCSD row or a DMP record class that does not exist.
- It fails if a collection retrieved by identifier names no system of records notice, if the assessment names no authority, or if a risk names no collection or mitigation.
- The page generator reads each retention from the DMP, so the assessment and the schedule cannot disagree, and it fails if the page differs from the file.
