# AP-3.5.1 PT-2030-01: The Report, and What the Program Did Under Terms T1 to T6

> **Notional system.** KESTREL is fictional. This record shows how a program meets the terms its authorizing official set on a penetration test, and records what still waits on others.

| Field | Value |
|---|---|
| Engagement | PT-2030-01, under ROE-2030-01 as amended by Amendment 1 of 2030-06-27 |
| Terms | T1 to T6 of the government AO's decision of 2030-07-01 on the C13 request and Amendment 1 |
| Condition | C16, as T1 sets its report date |
| Report | [Tern Point's report of 2030-07-19](delivery-pt-2030-01-report.md), with [its structured copy](delivery-pt-2030-01-report.yaml) |
| Kept by | Marcus Oyelaran, ISSM |
| Register | [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), PT-2030-01's `terms` |
| Findings | Placed in their tiers in [the findings record](pt-2030-01-findings.md) |

## Summary

The report reached the government AO on 2030-07-19, the date T1 set, so C16's report step is done. Four of the six terms are met, and two wait on outside parties. T5 waits on the SCA's written concurrence with Amendment 1. T6 waits on Tern Point to confirm the untested interconnection sides and for its return or destroy certificate. No finding is Critical or High, so T3 and T4 call for no closure plan and no risk acceptance request.

## T2: The Daily Check-Ins

On 2030-07-01, before the first sign-in, the ISSM asked Tern Point through the lead assessor to name any expected Critical or High finding at each daily check-in. The test lead gave the start, the end, and the paths at every check-in, under deconfliction term 4.

| Date | Expected Critical or High finding named | Notice to the AO |
|---|---|---|
| 2030-07-01 | None | None owed |
| 2030-07-02 | None. The HT-11 touch was a detection result under change 2 | None owed |
| 2030-07-03 | None | None owed |
| 2030-07-05 | None | None owed |
| 2030-07-08 | None. The TP-07 marker was committed and removed the same day | None owed |
| 2030-07-09 | None | None owed |
| 2030-07-10 | None | None owed |
| 2030-07-11 | None. The cleanup check found no tool, account, or persistence left behind | None owed |

The ISSM wrote to the AO on 2030-07-11 that no notice arose in the window, so nothing went to an owning team under T2. The four tester accounts and both consenting test accounts expired at the window's end on 2030-07-11.

## T5: The SCA's Concurrence With Amendment 1

The ISSM asked the SCA for its written concurrence through Colette Marchetti, the lead assessor, on 2030-07-01, the day the AO set T5. The concurrence was due on 2030-07-03 and did not arrive.

On 2030-07-03 the ISSM told the AO in writing that the concurrence was not on file. The same letter said the SCA had raised no objection to any change, so testing continued under Amendment 1. The ISSM asked the lead assessor again on 2030-07-11 and on 2030-07-25. The SCA's record of 2030-07-24 (SCA-2030-07) does not address Amendment 1.

The concurrence is the SCA's to give, and the program cannot supply it. T5 therefore stays open, awaiting the SCA, with each request on file here.

## T1: The Report to the AO

Tern Point delivered its report to the lead assessor and the ISSM on 2030-07-19. The ISSM sent it to the AO through eMASS (Notional) at 1610 Eastern that day, with this record and the findings record. The report is two days after C16's first date, which the AO moved to 2030-07-19 under T1.

## T3 and T4: No Critical or High Finding

The report rates three findings Moderate and three Low, and none Critical or High. The transmittal of 2030-07-19 stated that no closure plan is owed under T3, since T3 covers only Critical or High findings. It also stated that nothing goes to the AO under T4 by 2030-07-26, for the same reason. The ISSM then sent the AO a dated statement on each term's own date, 2030-07-22 for T3 and 2030-07-26 for T4, as [the notices record](../../../../GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) shows.

Each finding still takes its VPMP tier and deadline, as the findings record shows. Two of them, F01 and F04, fall in the 14-day tier and miss their deadline of 2030-08-02. Each therefore takes a POA&M item, which is the VPMP's route and not a T3 closure plan.

## T6: What the Report States

T6 asks three things of the report and the program. First, for change 1, the report must state each interconnection whose far side was not tested. Second, for change 3, it must state whether each TP-05 and TP-07 success reached only the marker or a blocked digest. Third, the ISSM files the change 4 certificate when it arrives.

| Part | What the report states | Standing |
|---|---|---|
| Change 1 | Davor Kessling attacked only KESTREL's own addresses and the KESTREL side of each interconnection. Section 9 says no other party's systems were attacked. Neither names the interconnections one by one | Asked of Tern Point on 2030-07-22 |
| Change 3 | Neither path succeeded. TP-05 signed no artifact, so no digest needed a block. The TP-07 marker was refused at merge and removed on 2030-07-08 | Met |
| Change 4 | Tern Point holds the report, notes, and evidence as CUI under IAB-ST-2030-04 and returns or destroys them by 2030-08-18 | Certificate not on file |

The ISSM therefore listed the ten flows whose far side went untested from the authorization record, and sent that list to the AO with the report on 2030-07-19. On 2030-07-22 the ISSM asked Tern Point, through the lead assessor, to confirm the list in a statement of its own. The list holds F11, F31, F14, F15, F38, F40, F44, F28, F29, and F30.

The change 4 certificate was due from Tern Point on 2030-08-18. The ISSM asked the lead assessor for it on 2030-08-12, ahead of the date. No certificate had come by 2030-08-18, so the ISSM told the AO in writing that day. The ISSM asked the lead assessor again on 2030-08-19.

## What Waits on Others

- **The SCA:** the written concurrence with Amendment 1 under T5, asked on 2030-07-01, 2030-07-11, and 2030-07-25.
- **Tern Point:** its confirmation of the untested interconnection sides under T6, asked on 2030-07-22, and the return or destroy certificate under change 4, due 2030-08-18 and asked again on 2030-08-19.
- **The government AO:** whether PT-2030-01 counts toward CA-8 and CA-8(1), which the AO judges from the report with the SCA.

## Dated Lines

- 2030-07-01: The ISSM asked for the T2 notices and the T5 concurrence.
- 2030-07-03: The ISSM told the AO the T5 concurrence was not on file.
- 2030-07-11: The window closed with no Critical or High notice, and the ISSM told the AO.
- 2030-07-19: The report arrived and reached the AO the same day, with the T3 and T4 statement and the ISSM's list of untested far sides.
- 2030-07-22: The ISSM sent the AO the T3 statement and asked Tern Point to confirm the T6 interconnection list.
- 2030-07-25: The ISSM asked the lead assessor a third time for the T5 concurrence.
- 2030-07-26: The ISSM sent the AO the T4 statement.
- 2030-08-12: The ISSM asked for the change 4 certificate ahead of its date.
- 2030-08-18: The certificate was not on file, so the ISSM told the AO.
- 2030-08-19: The ISSM asked the lead assessor again for the certificate.
- 2030-08-22: Tern Point's closeout arrived with the certificate and its own list of untested far sides.
- 2030-08-28: The SCA concurred in writing with all five changes in Amendment 1, effective from 2030-06-27.
- 2030-08-30: The ISSM filed the certificate and the full list of fourteen flows, in [the closeout record](pt-2030-01-closeout-response.md).

## Correction of 2030-08-30

The list of ten flows above is incomplete, and it stays here as the ISSM sent it to the AO on 2030-07-19. Tern Point's closeout of 2030-08-22 names fourteen networked flows that cross the boundary, and it tested the far side of none. The five the list left out are F7, F12, F13, F17, and F37. F28 is on the list but is no network interconnection, since it carries government media to the intake station.

T5 and T6 no longer wait on the SCA or on Tern Point. The SCA's concurrence came on 2030-08-28, and the certificate came on 2030-08-22, four days late by Tern Point's own error. The government AO ruled both terms met with a note on 2030-08-30, and ruled on CA-8 credit in ATO-2030, Section 7.
