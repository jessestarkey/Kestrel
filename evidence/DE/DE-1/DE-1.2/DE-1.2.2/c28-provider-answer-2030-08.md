# DE-1.2.2 The C28 Provider's August 2030 Deliveries: Receipt, PT-2029-01, and What Is Still Owed

> **Notional system.** KESTREL is fictional. This record shows how a program records a late supplier's deliveries, confirms receipt of a copy it asked for, and keeps each owed item dated.

| Field | Value |
|---|---|
| Delivery | [The provider's record of 2030-08-23](delivery-provider-2030-08.md), with [its structured copy](delivery-provider-2030-08.yaml) |
| Provider | Greywater Range Security Testing (Notional), the penetration testing provider under contract C28 |
| Received | 2030-08-23, through the C28 contracting officer, with the drive's passphrase sent to the ISSM separately |
| Read and confirmed | 2030-08-30, by Marcus Oyelaran, ISSM, with the supply chain lead and the Security Team's detection engineers |
| Decision read with it | The government AO's decision ATO-2030 of 2030-08-30, Section 11.5 and condition A18 |
| Registers | [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml), [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml) PT-2029-01, and [`suppliers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) finding SCRM-28 |
| Earlier record | [The July answer](c28-provider-answer-2030-07.md) |

## Summary

The provider met three of its August items late and still owes the fourth. The log and notes copy came 16 days late, the backup expiry certification two days late, and the PT-2029-01 answers 14 days late. The ISSM confirmed receipt of the copy in writing on 2030-08-30, ahead of the 2030-09-06 date the AO set. That confirmation starts the provider's clock to destroy its own copy.

## Each Delivery and Each Miss

| Item | Due | Arrived | Standing on 2030-08-31 |
|---|---|---|---|
| Copy of the EMU-2030-01 execution log and operator notes | 2030-08-07, moved by the ISSM on 2030-07-25 | 2030-08-23 | Received, 16 days late. Receipt confirmed 2030-08-30 |
| Certification that the log and notes are destroyed | 2030-08-07 | Not yet | Due within five business days of the receipt, by 2030-09-09 counting Labor Day |
| Certification that the backups of the four certification 1 holdings expired | 2030-08-21 | 2030-08-23 | Accepted, two days late. The last set expired on 2030-08-19 |
| Answers on PT-2029-01 | 2030-08-09, the provider's own date | 2030-08-23 | Accepted, 14 days late |
| Requirement 3.1.10 on the provider's CMMC POA&M | 2030-08-30, the provider's own target | Not on file when this record was written | Open, 41 of 46 endpoints locking on 2030-08-23 |
| C3PAO closeout result | 2030-12-21 | Not yet due | Verification booked for 2030-09-17 |

The ISSM asked for the PT-2029-01 answers on 2030-08-12, three days after the provider's own date. That request is now in `contracts.yaml` beside the requests of 2030-08-08 and 2030-08-22.

## The Copy and Its Receipt

The ISSM collected the drive from the contracting officer and unlocked it with the passphrase sent by the separate channel. The detection engineers opened all three files on 2030-08-29 and found each one readable. These are the execution log revision 2, Callum Ferreira's 31 pages of notes, and the capture server record for step 3.

On 2030-08-30 the ISSM confirmed to the provider in writing, through the contracting officer, that the drive arrived and all three files read. The provider now destroys its primary copy within two business days and certifies it within three business days after. Its backups expire 35 days after that destruction, and it certifies the expiry within two business days of it.

The capture server record is the only record of step 3 in DEF-0002. It shows the engineer's VDI session reaching the capture page at 09:41Z and posting the form at 09:43Z on 2030-05-05. The detection engineers compare those times with the web proxy records, if those still hold that day, by DEF-0002's date of 2030-09-26.

## PT-2029-01

The provider states that PT-2029-01 never ran, in its window or at any time after. No tester sent traffic to KESTREL or signed in to any of its systems. No report exists and none will come, and the provider invoices nothing for it.

This confirms the program's correction of 2030-06-26 from the provider's side (`evidence/AP/AP-3/AP-3.5/AP-3.5.1/2029-correction.md`). The ISSM recorded the fact against PT-2029-01 in `pentest.yaml` on 2030-08-30, as `ran: false` with this delivery as its record. The engagement's status stays scheduled only because the register has no status for an engagement that never ran. POAM-2030-001 already holds the gap, and PT-2030-01 is the full test of record for 2030.

The provider also states that the three requests of 2029 and 2030 reached an unmonitored mailbox. That explains its silence but does not excuse it, as the provider itself says. The same staffing change kept PT-2029-02 from ever being scheduled.

## What Stays in Place

The stop on new CUI under C28 stays, as GOV-2030-032 set it. The provider still lacks a final certificate and the log and notes certification. SCRM-28 stays open to 2030-12-21, and no new task order goes under C28 until every owed item is on file.

The AI red team RT-2029-01 still sits under C28, and no AI use case may rely on it for Certification to Field. Ingrid Solberg and the ISSM name a provider route for RT-2029-01 by 2030-10-31 under condition A18.

## What Waits on the Provider

- The destruction certification for the log and notes, due by 2030-09-09.
- The backup expiry certification for the log and notes, due two business days after the backups expire.
- The requirement 3.1.10 report the provider promised for 2030-08-30.
- The C3PAO closeout result, by 2030-12-21, after the verification of 2030-09-17.

## Dated Lines

- 2030-08-12: The ISSM asked for the PT-2029-01 answers, promised by 2030-08-09.
- 2030-08-23: The copy, the backup expiry certification, and the PT-2029-01 answers arrived through the contracting officer.
- 2030-08-29: The detection engineers opened all three files on the drive.
- 2030-08-30: The ISSM confirmed receipt in writing and recorded PT-2029-01 as never run.
