# C28 Provider Response of July 2030: The EMU-2030-01 Report, the CUI Certifications, and the CMMC Closeout

> **Notional system.** KESTREL is fictional. This record shows what a late penetration testing provider's July deliveries under contract C28 hold.

| Field | Value |
|---|---|
| From | Odile Brannock, account lead, Greywater Range Security Testing (Notional), the C28 provider |
| To | Marcus Oyelaran, ISSM, through the C28 contracting officer |
| Date of this record | 2030-07-24, on the demo clock |
| Deliveries it covers | The report of 2030-07-12, the first certification of 2030-07-15, the extension request of 2030-07-22, and the partial second certification of 2030-07-24 |
| Answers | The ISSM's letter of 2030-06-28 (`evidence/DE-1.2.2/c28-provider-answer-2030-06.md`) and the firm's own promises of 2030-06-26 (`evidence/DE-1.2.2/delivery-provider-2030-06.md`) |
| Contract | C28, clause KC-84 and DFARS 252.204-7021 in its CUI set |

Greywater Range Security Testing, its account lead, and its lead operator, Callum Ferreira, are notional. The firm is not Tern Point, which tests for the SCA under its own subcontract.

## Summary

The firm is late again on the report and short on the second certification. The EMU-2030-01 report came on 2030-07-12, two days after the promised 2030-07-10. The first CUI certification came on time on 2030-07-15, but it covers primary storage only, since backup copies remain until 2030-08-19. The second certification, due 2030-07-24, covers the captured artifacts only. The execution log and operator notes are not certified. The firm asked on 2030-07-22 to keep them to 2030-08-07, and no written move of the date is on file.

## Status of Each Commitment

| Commitment | Due | Delivered | Result |
|---|---|---|---|
| EMU-2030-01 campaign report, EMU-2030-01-R | 2030-07-10, after a first due date of 2030-06-05 | 2030-07-12 | Delivered two days late, with a revised execution log |
| Certification 1: ROE-2029-01, the PT-2029-01 architecture extracts, ROE-EMU-2030-01, and the TA-01 emulation plan | 2030-07-15 | 2030-07-15 | Delivered for primary storage. Backup copies age out by 2030-08-19 |
| Certification 2: the EMU-2030-01 captured artifacts | 2030-07-24 | 2030-07-24 | Delivered. Destroyed on 2030-07-23 |
| Certification 2: the EMU-2030-01 execution log and operator notes | 2030-07-24 | Not delivered | Held for the comparison with the program's scoring. Extension to 2030-08-07 requested, not granted on file |
| C3PAO closeout result | Within five business days of the C3PAO's verification, and by 2030-12-21 | Not yet due | Verification booked for 2030-09-17 |
| Answers on PT-2029-01 | Asked since 2029-07-09 (`tools/pentest/pentest.yaml`) | Not delivered | The firm commits to answer by 2030-08-09 |

## 1. The EMU-2030-01 Report

The firm delivered report EMU-2030-01-R on 2030-07-12 through the contracting officer. It is two days past the date the firm set itself. The report carries a revised execution log, which replaces the log of 2030-06-26 and adds the sub-steps the firm's operator notes record.

Every time is in UTC. The repository names no account or workstation for the consenting test engineer, so this record names them by role. "Believed seen" is the firm's belief from outside before it read the program's scoring. The last column states the firm's view after reading the scoring in the ISSM's letter of 2030-06-28.

| Step | Technique | Start | Host | Account | Action | Believed seen | After the program's scoring |
|---|---|---|---|---|---|---|---|
| 1 | T1566.001 | 2030-05-05 09:12Z | The consenting test engineer's VDI session, reached through the engineer's mailbox | The consenting test engineer's account | Lure mail sent with a document that links to the capture page | No | Agree, missed |
| 2 | T1566.001 | 2030-05-05 09:40Z | The consenting test engineer's VDI session | The consenting test engineer's account | Document opened, then the link followed at 09:41Z | No | Agree, the endpoint records match the firm's times |
| 3 | T1566.001 | 2030-05-05 09:43Z | The firm's capture server, outside the boundary | The consenting test engineer's account | Username and password typed into the capture page | No | Not scored by the program. Only the firm's server records this step |
| 4 | T1078 | 2030-05-07 14:36Z | The firm's operator host, outside the boundary, signing in to Entra ID | The consenting test engineer's account | Sign-in with the harvested password, which the operator host accepted with no certificate prompt | Partial | Agree, detected at 14:47Z |
| 5 | T1550.001 | 2030-05-07 14:52Z | The firm's operator host, through Entra ID | The consenting test engineer's account | User consent to the firm's test application for delegated mail and file read with offline access. No admin approval request appeared | No | Agree, missed |
| 6 | T1550.001 | 2030-05-08 09:30Z | The firm's operator host, through Entra ID | The firm's test application, acting for the engineer | Token use resumed after the 08:05Z password reset, and continued daily to 2030-05-21 16:20Z | No | Agree, missed |
| 7 | None, cleanup | 2030-05-22 17:00Z | The firm's own tenant | The firm's test application | Application registration deleted in the firm's tenant, which ended its tokens | Not applicable | See observation 4 |

No stop condition was reached. The firm saw nothing it judged to be real mission data in the clear.

## 2. Where the Firm Agrees and Disagrees With the Scoring

The firm agrees with the result in `evidence/DE-1.2.2/emu-2030-01-scoring.md`. T1078 was detected within 60 minutes, and T1566.001 and T1550.001 were missed. The firm also accepts that the alert at 14:47Z, not a routine reset, led to the reset at 08:05Z. The firm raises four points the scoring does not address.

1. **The password sign-in.** The firm signed in with a password alone, and no certificate was asked for. The tenant baseline states that no user signs in with a password (`infra/identity/tenant-baseline.yaml`, MS.AAD.2.4v1). The scoring calls T1078 detected but does not ask why the sign-in was allowed at all. The firm cannot see KESTREL's sign-in policies, so it cannot say which exclusion admitted the account.
2. **The consent screen.** The engineer's account saw a user consent screen, not an admin approval request. That matches the question DEF-0003 already carries about `user_consent_policies: []`. The firm's screen capture of the prompt is in the report.
3. **The platform result for T1550.001.** BAS-0001 scored T1550.001 as detected (`evidence/DE-1.2.1/BAS-0001.md`). That scenario requests consent, while the campaign completed a grant and used its tokens for 14 days. The firm reads the platform result as no evidence that the rule fires on a grant.
4. **What the firm could not remove.** Deleting the application in the firm's tenant ended its tokens. The firm cannot remove the service principal or the delegated grant in the KESTREL tenant. The scoring records that nobody revoked the consent. The firm asks the program to confirm both are gone.

## 3. The CUI Certifications

### Certification 1, delivered 2030-07-15

The firm destroyed ROE-2029-01, the PT-2029-01 architecture extracts, ROE-EMU-2030-01, and the TA-01 emulation plan on 2030-07-15. Each was purged from the firm's assessed system by cryptographic erase under NIST SP 800-88. None was returned, since the program already holds every original. The signed certification names each holding and its method.

The certification covers primary storage only. Encrypted copies of the four holdings remain in the firm's backup set, which rotates every 35 days. The last backup set holding them expires on 2030-08-19. The firm will certify that expiry in writing by 2030-08-21.

### Certification 2, delivered in part on 2030-07-24

The firm destroyed the EMU-2030-01 captured artifacts on 2030-07-23 by the same method. These were the copies of the engineer's mail and file listings taken as proof of access. The firm certified that destruction on 2030-07-24.

The execution log and operator notes are not certified. The firm wrote to the ISSM on 2030-07-22 and asked to keep them until 2030-08-07. The program's engineers will compare the report with their scoring, and the notes hold the only record of step 3. The letter of 2030-06-28 keeps the date at 2030-07-24 unless the ISSM moves it in writing. No such move is on file, so this part is late from 2030-07-25.

## 4. CMMC Level 2 Closeout

The Conditional Level 2 (C3PAO) status of 2030-06-24 still stands in SPRS, at 107 of 110. The firm closed 3.3.4 and 3.8.9 on its POA&M on 2030-07-19, by its own review. Requirement 3.1.10 remains open, with the firm's target of 2030-08-30. The C3PAO has booked its closeout verification for 2030-09-17. No final certificate is issued until that verification passes. The firm will send the result within five business days of receiving it, and by 2030-12-21 at the latest.

The firm accepts the ISSM's decision that the stop on new CUI stays. It has received no KESTREL CUI since 2030-06-20.

## 5. PT-2029-01

This record does not answer the ISSM's questions on PT-2029-01. The firm commits to answer them by 2030-08-09. The destruction of ROE-2029-01 and the extracts does not stop that answer, since the firm answers from its own engagement records.

## What the Firm Could Not Settle

- The firm cannot judge from outside why the sign-in at step 4 needed no certificate. Only KESTREL's sign-in policies and logs can answer that.
- The firm cannot confirm that the service principal and grant are gone from the KESTREL tenant.
- The firm accepts that SCRM-28 stays open to 2030-07-31 (`tools/suppliers/suppliers.yaml`), and that its late execution log certification and PT-2029-01 answer bear on whether it closes then.
