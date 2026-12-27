# C28 Provider Response of August 2030: The Notes Copy, the Backup Expiry, PT-2029-01, and Requirement 3.1.10

> **Notional system.** KESTREL is fictional. This record shows what a late penetration testing provider's August deliveries under contract C28 hold.

| Field | Value |
|---|---|
| From | Odile Brannock, account lead, Greywater Range Security Testing (Notional), the C28 provider |
| To | Marcus Oyelaran, ISSM, through the C28 contracting officer |
| Date of this record | 2030-08-23, on the demo clock |
| Deliveries it covers | The copy of the EMU-2030-01 execution log and operator notes, the backup expiry certification, and the answers on PT-2029-01, all sent on 2030-08-23 |
| Answers | The ISSM's letter of 2030-07-25 (`evidence/DE-1.2.2/c28-provider-answer-2030-07.md`) and the repeated requests of 2030-08-08, 2030-08-12, and 2030-08-22 (`tools/contracts/contracts.yaml`, the dated lines of `evidence/DE-1.2.2/c28-provider-answer-2030-07.md`, and `tools/suppliers/suppliers.yaml` finding SCRM-28) |
| Contract | C28, clause KC-84 and DFARS 252.204-7021 in its CUI set |

Greywater Range Security Testing, its account lead, its lead operator Callum Ferreira, and its records custodian Anneke Holloway are notional.

## Summary

The firm is late on all three commitments that fell due in August, and one of them is still only partly met. The copy of the execution log and operator notes went to the program on 2030-08-23, sixteen days after the moved date of 2030-08-07. The firm has not destroyed its own copy yet, since the ISSM's condition requires the program to hold the copy first. The backup expiry certification went out on 2030-08-23, two days late. The PT-2029-01 answers went out on 2030-08-23, fourteen days late. They state that the engagement never ran and that no report exists.

## Status of Each Commitment

| Commitment | Due | Delivered | Result |
|---|---|---|---|
| Copy of the EMU-2030-01 execution log and operator notes | 2030-08-07, moved by the ISSM on 2030-07-25 | 2030-08-23 | Delivered sixteen days late |
| Certification that the execution log and operator notes are destroyed | 2030-08-07 | Not delivered | Waits on the program's receipt of the copy. Backup copies then age out 35 days later |
| Certification that the backup copies of the four certification 1 holdings expired | 2030-08-21 | 2030-08-23 | Delivered two days late. The last set expired on 2030-08-19 |
| Answers on PT-2029-01 | 2030-08-09, by the firm's own promise | 2030-08-23 | Delivered fourteen days late. The engagement did not run |
| Requirement 3.1.10 on the firm's CMMC POA&M | 2030-08-30, the firm's own target | Not yet due | In progress, not closed |
| C3PAO closeout result | Within five business days of the verification, and by 2030-12-21 | Not yet due | Verification still booked for 2030-09-17 |

## 1. The Execution Log and Operator Notes

### Why the firm missed 2030-08-07

The ISSM moved the date to 2030-08-07 on the condition that a copy reach the program before the firm destroys its own. The firm did not prepare the copy until after the ISSM's request of 2030-08-08. The firm then spent the week of 2030-08-12 redacting one field, which is set out below. The firm gives no other reason, and it accepts that the delivery is late.

### What the copy holds

The firm sent the copy on 2030-08-23 on one encrypted drive that uses a FIPS 140-3 validated module. The firm's courier carried it to the C28 contracting officer, and the passphrase went to the ISSM by a separate channel. The copy holds three files.

| File | Content | Changes from the firm's own copy |
|---|---|---|
| EMU-2030-01 execution log, revision 2 | The seven steps of the report of 2030-07-12, with every sub-step and UTC time | None |
| Operator notes of Callum Ferreira, lead operator | His running notes for 2030-05-05 to 2030-05-22, 31 pages | None |
| Capture server record for step 3 | The capture page's request log for 2030-05-05, with source address, user agent, and time of each request | The typed password is replaced by a marker, since the program reset that password on 2030-05-08 |

The capture server record is the only record of step 3. It shows the engineer's VDI session reached the capture page at 09:41Z and posted the form at 09:43Z. The program can compare those times with its own web proxy records for DEF-0002.

### What the firm still owes

The firm asks the ISSM to confirm in writing that the program received the drive and can read all three files. The firm will destroy its own primary copy by cryptographic erase under NIST SP 800-88 within two business days of that confirmation. It will certify that destruction within three business days after it.

The firm also has to state a limit it did not state in July. Encrypted copies of the log and notes sit in the firm's backup set, which rotates every 35 days. The last backup set holding them will expire 35 days after the primary destruction. The firm will certify that expiry in writing within two business days of it, as it did for certification 1.

## 2. The Backup Expiry Certification

The firm certified on 2030-08-23 that the last backup set holding ROE-2029-01, the PT-2029-01 architecture extracts, ROE-EMU-2030-01, and the TA-01 emulation plan expired on 2030-08-19. The backup system purged the set's encryption key on expiry, which renders its contents unrecoverable. Anneke Holloway, the firm's records custodian, checked the backup catalog on 2030-08-20 and found no set naming any of the four holdings.

The certification was due on 2030-08-21. It went out two days late, together with the other deliveries in this record. With it, the firm's certification 1 now covers primary storage and backups for all four holdings.

## 3. PT-2029-01

The ISSM asked on 2029-07-09, 2029-10-15, and 2030-02-19 whether PT-2029-01 ran in its window and when its report would come (`tools/pentest/pentest.yaml`). The firm answers from its own engagement records, as it said it would in July.

1. **Whether it ran.** PT-2029-01 did not run. No tester of the firm sent traffic to KESTREL or signed in to any KESTREL system between 2029-02-05 and 2029-02-23, or at any time after.
2. **Why it did not run.** In January 2029, the firm moved the three testers named on the roster of 2028-12-30 to another customer's engagement. It named no replacements, and it did not tell the program.
3. **The report.** No report exists, and none will come. The firm holds no findings, evidence, or test data from PT-2029-01. The ROE and architecture extracts it held are covered by certification 1 and the backup expiry certification above.
4. **The unanswered requests.** The three requests reached the firm's former contracts mailbox, which nobody monitored after a staff change in mid-2029. The firm learned of them only in June 2030, when the ISSM's letters through the contracting officer repeated them. That is the firm's failure, and it does not excuse the silence.
5. **Billing.** The firm invoiced nothing for PT-2029-01 under C28, and it will not invoice for it.

The same staffing change also explains why the external test PT-2029-02 was never scheduled. The firm notes that the program's correction of 2030-06-26 already records that PT-2029-01 never ran (`evidence/AP-3.5.1/2029-correction.md`). This answer confirms that from the firm's side.

## 4. CMMC Level 2 and Requirement 3.1.10

The Conditional Level 2 (C3PAO) status of 2030-06-24 still stands in SPRS at 107 of 110. Requirement 3.1.10 is still open on the firm's POA&M, with the target of 2030-08-30.

On 2030-08-23, session lock with a pattern-hiding display after 15 minutes of inactivity is enforced on 41 of the 46 endpoints in the firm's assessed system. The other five are lab hosts that run long unattended test jobs. The firm is moving those jobs to a service account so the lab hosts can lock as well. Its own review has not yet checked any of the 46 endpoints.

The firm will report on 2030-08-30 whether the target was met. The C3PAO's closeout verification stays booked for 2030-09-17. No final certificate exists until that verification passes. The firm has received no KESTREL CUI since 2030-06-20 and accepts that the stop stays.

## What the Firm Could Not Settle

- The firm cannot destroy its own copy of the log and notes until the program confirms receipt, so that certification cannot be dated yet.
- The firm cannot say whether the program's web proxy records still hold 2030-05-05, which the capture server record needs for comparison.
- The firm accepts that SCRM-28 stays open to 2030-12-21 under GOV-2030-032, and that no new task order comes under C28 until every owed item is on file.
