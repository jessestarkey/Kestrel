# Decision: The C13 Request on the PT-2030-01 Report Date, and Amendment 1 to ROE-2030-01

> **Notional system.** KESTREL is fictional. This record shows what the government AO's decisions on a late test report and on amended rules of engagement hold.

| Field | Value |
|---|---|
| Decision by | The government AO |
| Prepared by | The AO's action officer (Notional) |
| Matters | The C13 request of 2030-06-27, and Amendment 1 to ROE-2030-01, sent 2030-06-27 under C16 |
| Records read | `evidence/AP-3.5.1/c13-request-pt-2030-01.md`, `evidence/AP-3.5.1/roe-2030-01-amendment-1.md`, `evidence/AP-3.5.1/delivery-roe-2030-01-signature.md`, `evidence/AP-3.5.1/roe-2030-01-prerequisites.md`, `evidence/AP-3.5.1/roe-2030-01.md`, `tools/pentest/pentest.yaml`, `tools/authorization/iatt.yaml` |
| Received | 2030-06-27, through eMASS (Notional) |
| Decision date | 2030-07-01, on the demo clock |
| Decision 1 | The C13 request is granted with conditions T1 to T4 |
| Decision 2 | No objection to Amendment 1, with conditions T5 and T6 |
| Sent to | Marcus Oyelaran, ISSM, with copies to Dana Whitfield, program manager, and Colette Marchetti, the SCA's lead assessor (Notional) |

## Decision 1: The Report Date of PT-2030-01

The government AO grants the request with conditions. The report of PT-2030-01 may reach the AO on 2030-07-19, in place of the 2030-07-17 date in C16. This is the only date this decision moves.

### Why

The request names the cause and the party responsible, as C13 requires. Tern Point Security Testing (Notional) received the rules on 2030-06-11 and signed on 2030-06-26. Its own signature states that the delay is its own (`evidence/AP-3.5.1/delivery-roe-2030-01-signature.md`).

The AO accepts that the two-day shortfall comes from a party outside the program. Ruling 4 of the decision on ATO-2029 requires every path, TP-01 to TP-08, and the external perimeter block. The AO will not trade a path for two days.

The ISSM sent the request on 2030-06-27, twenty days before C13 required it. The AO credits that early notice. The AO also notes that the rules reached Tern Point eleven days before the first window opened, which left little margin for any review.

The program met all eight of Tern Point's prerequisites by 1530 Eastern on 2030-06-28 (`evidence/AP-3.5.1/roe-2030-01-prerequisites.md`). Testing can therefore start on 2030-07-01 as Tern Point planned.

### Conditions

| ID | Condition | Owner | Due |
|---|---|---|---|
| T1 | The report of PT-2030-01 reaches the AO through eMASS (Notional) by 2030-07-19. It reaches the AO on the same day it reaches the lead assessor and the ISSM. This date does not move again. A report after 2030-07-19 is a slip of C16 | Marcus Oyelaran, ISSM, with Colette Marchetti, the SCA's lead assessor (Notional) | 2030-07-19 |
| T2 | Through the lead assessor, the ISSM asks Tern Point to name, at each daily check-in, any finding it expects to rate Critical or High. The ISSM tells the AO in writing within one working day of each such notice, and routes it to the owning team that day | Marcus Oyelaran, ISSM | 2030-07-11, and one working day after each notice |
| T3 | Within one working day of the report, the ISSM sends the AO a closure plan for each Critical or High finding. Each entry names its owner, its closure date on or before 2030-07-31, or the date it goes to the Risk Acceptance Process | Marcus Oyelaran, ISSM | 2030-07-22 |
| T4 | Any Critical or High finding that cannot close by 2030-07-31 goes to the AO in writing by 2030-07-26, with the risk acceptance request or the component the program proposes to exclude | Marcus Oyelaran, ISSM | 2030-07-26 |

### What This Means for C16

C16 stays open. Its report date becomes 2030-07-19 under T1. The rules and window steps of C16 are done, and Decision 2 below answers the amended rules.

POAM-2030-001 milestone 5 moves to 2030-07-19. Milestone 6 stays at 2030-07-31. The program records the move with this decision as its basis.

### What This Means for the Addendum Due 2030-07-31

The addendum under C11 stays due 2030-07-31. Each Critical or High finding of the test is still closed or accepted by that date. This decision moves neither date.

The later report leaves twelve days for closure work, and T2 lets that work start during the window. The AO reminds the program of the record the AO decided on 2030-05-06. In the flight safety and keys tier, a High risk is never carried (`evidence/GV-5.7.4/decision-iatt-2028-ext2.md`).

A Critical or High finding in that tier therefore closes by 2030-07-31, or the program proposes to exclude the component from production. The Risk Acceptance Process is not a route for that tier.

Item 2 of C11, the RAR reissued by the SCA, stays due 2030-07-24. The report on 2030-07-19, a Friday, leaves the SCA three working days. This decision does not move that date. If the SCA cannot meet it, the request under C13 must reach the AO by 2030-07-17 and name the cause.

C13 stays open. Its first step is answered by this decision. Its second step, a request for the addendum or for any other report that cannot meet its date, stays due 2030-07-17.

This grant is not an extension of the interim authorization to test. IATT-2028-EXT2 still ends on 2030-08-31. The AO still decides by 2030-08-30 on a complete addendum received by 2030-07-31.

## Decision 2: Amendment 1 to ROE-2030-01

The government AO has no objection to Amendment 1. The AO held the amended rules and the new window from 2030-06-27, before any tester ran under them. Testing may run under Amendment 1 from 2030-07-01.

### Each Change

| No. | Change | The AO's view |
|---|---|---|
| 1 | Testers attack only KESTREL's own addresses, tenant, and subscriptions | No objection. No interconnection agreement gives KESTREL the right to authorize a test of another party's side. The KESTREL side of each interconnection and the external perimeter block stay in scope |
| 2 | A touch of a deception asset is no breach, and the report records it as a detection result | No objection. The touch tests the deception layer in `infra/deception/deception.yaml`, which is a result the AO wants |
| 3 | A released change is an inert marker removed the same day, and a signed artifact is blocked by digest | No objection. It lets TP-05 and TP-07 succeed without changing production or breaching CHG-2030-0071 (Notional) |
| 4 | Tern Point holds findings and evidence as CUI under IAB-ST-2030-04, and returns or destroys them within 30 days | No objection. The subcontract, not C28, binds Tern Point. C28's supplier certificate ended on 2030-06-20 |
| 5 | The window becomes 2030-07-01 to 2030-07-11, with the report by 2030-07-19 | Decided under Decision 1 |

### Conditions

| ID | Condition | Owner | Due |
|---|---|---|---|
| T5 | File the SCA's written concurrence with Amendment 1. The rules name the SCA for any change to them (`evidence/AP-3.5.1/roe-2030-01.md`, Contacts). The amendment records only that it was returned through the lead assessor, which is not the same as the SCA's agreement. If the SCA objects to a change, testing under that change stops until the AO hears from the ISSM | Marcus Oyelaran, ISSM, with Colette Marchetti, the SCA's lead assessor (Notional) | 2030-07-03 |
| T6 | The report states, for change 1, each interconnection whose far side was not tested. For change 3, it states whether each TP-05 and TP-07 success reached only the marker or a blocked digest. The ISSM files Tern Point's return or destroy certificate under change 4 when it arrives | Marcus Oyelaran, ISSM | 2030-07-19 for the report, 30 days after the report for the certificate |

### A Record the AO Notes

The pentest register first said the CSSP notice of 2030-06-16 carried the testers' source addresses. Tern Point had given no address by then. The program corrected the register on 2030-06-26 (`tools/pentest/pentest.yaml`, `corrections`).

That entry was an internal register, and the AO finds no report to the AO that repeated it. The AO does not count it as an inaccurate report under the end-on-notice term. The AO expects the program to check such entries against their source before they reach any report.

## What the Program Must Do Next

1. Record this decision against C13, C16, and POAM-2030-001, with milestone 5 at 2030-07-19.
2. File the SCA's concurrence with Amendment 1 by 2030-07-03 under T5.
3. Send each expected Critical or High notice to the AO within one working day under T2.
4. Send the report by 2030-07-19 under T1, and the closure plan by 2030-07-22 under T3.
5. Send any finding that cannot close by 2030-07-26 under T4, and the addendum by 2030-07-31.

## What This Decision Does Not Decide

This decision does not decide the ATO or the addendum. It does not decide whether PT-2030-01 counts toward CA-8 and CA-8(1), which the AO judges from the report with the SCA. It moves no other date in C11, C13, C14, C15, or POAM-2030-001.
