# DE-1.2.2 The C28 Provider's Answer of June 2030: What the Program Decided and Asked

> **Notional system.** KESTREL is fictional. This record shows how a program answers a late supplier delivery on its assessment status, its CUI holdings, and a campaign log.

| Field | Value |
|---|---|
| Answer | [The provider's answer of 2030-06-26](delivery-provider-2030-06.md), to the ISSM's requests of 2030-06-05, 2030-06-08, and 2030-06-22 |
| Provider | Greywater Range Security Testing (Notional), the penetration testing provider under contract C28 |
| Read | 2030-06-27, by Marcus Oyelaran, ISSM, with the supply chain lead |
| Decided and sent | 2030-06-28, through the C28 contracting officer |
| Registers | [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml), [`suppliers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) finding SCRM-28, and [`emulation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml) |

## Summary

The provider answered late and in part. The program records three decisions on its answer. First, the Conditional CMMC status meets C28's CMMC term until 2030-12-21. Second, the stop on new CUI stays. Third, the program asks in writing for the return or destruction of every KESTREL holding, on two dates.

## The Conditional Status

The provider holds a Conditional Level 2 (C3PAO) status, scored 107 of 110, posted in SPRS on 2030-06-24. Three requirements of NIST SP 800-171 sit on its POA&M, with the closeout due 2030-12-21. No final certificate is issued until the C3PAO verifies that closeout.

The provider asked whether the status meets KC-84 and KC-85. Neither clause carries a CMMC term. KC-84 requires rules of engagement for each test, and KC-85 requires the AI red team's scope. The CMMC term in C28 is DFARS 252.204-7021, carried in the CUI set.

On one hand, a Conditional Level 2 (C3PAO) status is a valid status under the CMMC program for 180 days, and it meets that clause while it lasts. On the other hand, it ends on 2030-12-21 unless the closeout is verified. The ISSM therefore records that the status meets DFARS 252.204-7021 until 2030-12-21, and that KC-84 and KC-85 are not affected by it. The contract register records the status with that end date, so its check fails on 2030-12-22 if no final certificate is on file.

## The Four Days Without a Status

The provider's certificate ended on 2030-06-20, and the Conditional status was posted on 2030-06-24. For those four days, the provider held KESTREL CUI on a system with no valid assessment or status. The provider states that it received no new CUI after the ISSM's stop of 2030-06-20, and the program's records agree.

The program cannot undo the gap, and it records it in the contract register as it happened. Even so, the CUI stayed on the same system the C3PAO assessed from 2030-06-10 to 2030-06-13. The supply chain lead carries the gap in SCRM-28, which stays open to its due date of 2030-07-31.

## The Stop on New CUI

The stop on new CUI stays in force, although the status now meets the clause. The provider has missed every C28 date since 2029, and its PT-2029-01 answers are still open. PT-2030-01 runs under the SCA's subcontract with Tern Point, so the program needs none of this provider's systems. The stop lifts only when three things are on file: a final certificate, the EMU-2030-01 report, and answers on PT-2029-01.

## The Request to Return or Destroy KESTREL CUI

The provider will certify return or destruction within ten business days of the program's request. The ISSM sent that request on 2030-06-28 in two parts, since the provider still needs the campaign records to finish its report.

| Holding | Due | Why this date |
|---|---|---|
| ROE-2029-01, the PT-2029-01 architecture extracts, ROE-EMU-2030-01, and the TA-01 emulation plan | 2030-07-15 | Ten business days from 2030-06-28, with 2030-07-04 a holiday. No open work needs these |
| The EMU-2030-01 execution log, operator notes, and captured artifacts | 2030-07-24 | Ten business days after the report the provider promises by 2030-07-10 |

Each certification goes to the ISSM in writing and names which holdings were returned and which destroyed. If the report slips past 2030-07-10, the second date stays 2030-07-24 unless the ISSM moves it in writing.

## The Campaign Log

The execution log came 21 days late, and the report is still outstanding. The Security Team scored the log against KESTREL's own telemetry on 2030-06-28 ([the scoring](emu-2030-01-scoring.md)). T1078 was detected, while T1566.001 and T1550.001 were missed, so each miss is a finding in the detection backlog.

## What Waits on the Provider

Four things wait on the provider: the campaign report by 2030-07-10, the two certifications by 2030-07-15 and 2030-07-24, the C3PAO's closeout result by 2030-12-21, and its answers on PT-2029-01.
