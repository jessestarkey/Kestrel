# C28 Provider Response of June 2030: Assessment Status, CUI Holdings, and the EMU-2030-01 Execution Log

> **Notional system.** KESTREL is fictional. This record shows what a late penetration testing provider's answer under contract C28 holds.

| Field | Value |
|---|---|
| From | Odile Brannock, account lead, Greywater Range Security Testing (Notional), the C28 provider |
| To | Marcus Oyelaran, ISSM, through the C28 contracting officer |
| Date | 2030-06-26, on the demo clock |
| Answers | The ISSM's requests of 2030-06-05, 2030-06-08, and 2030-06-22 |
| Contract | C28, clauses KC-84 and KC-85 |

Greywater Range Security Testing, its account lead, and its assessor are notional. The firm is not Tern Point, which tests for the SCA under its own subcontract.

## Summary

This answer is late on every count that the ISSM raised. The firm missed the 2030-06-20 date for its assessment status and the 2030-06-05 date for the EMU-2030-01 log and report. It now delivers only part of what the three requests asked for. It sends a Conditional CMMC Level 2 status rather than a final certificate. It sends the EMU-2030-01 execution log, but the campaign report is not ready. It does not certify the return or destruction of KESTREL CUI.

## 1. SPRS Assessment and CMMC Level 2 Certificate

The ISSM asked on 2030-06-08 for a new SPRS assessment and a current certificate before 2030-06-20. The firm did not meet that date and did not answer it. The firm regrets that it also left the 2030-06-22 request unanswered for four days.

| Item | Status |
|---|---|
| C3PAO assessment | Held 2030-06-10 to 2030-06-13 by a notional authorized C3PAO the firm engaged |
| Result | Conditional Level 2 (C3PAO) status, with a score of 107 of 110 |
| Status posted | 2030-06-24, and visible in SPRS from that date |
| Open requirements | NIST SP 800-171 requirements 3.1.10, 3.3.4, and 3.8.9, each worth one point, on the firm's POA&M |
| POA&M closeout due | 2030-12-21, which is 180 days from the status date |
| Final certificate | Not issued, and not issued until the C3PAO verifies the closeout |
| New SPRS self-assessment | Not separately submitted, since the C3PAO result now stands in SPRS for Level 2 |

The firm held no valid assessment or status from 2030-06-20 to 2030-06-24. KESTREL CUI sat on the firm's assessed system through those four days. The firm states that it received no new KESTREL CUI after 2030-06-20, and that matches the ISSM's stop of that date.

The firm reads the Conditional status as meeting the CMMC requirement in C28 until 2030-12-21. Whether it meets KC-84 and KC-85 is the program's decision, not the firm's. The firm will send the C3PAO's closeout result within five business days of receiving it.

## 2. Return or Destruction of KESTREL CUI

The written certification is not delivered. The firm does not certify return or destruction, because it holds a Conditional status and still needs the EMU-2030-01 records to finish the report. The firm holds the following KESTREL CUI under C28 as of 2030-06-26.

| Holding | Held since |
|---|---|
| ROE-2029-01 and the architecture extracts issued for PT-2029-01 | 2028-12-30 |
| ROE-EMU-2030-01 and the TA-01 emulation plan | 2029-12-21 |
| The EMU-2030-01 execution log, operator notes, and captured artifacts | 2030-05-04 to 2030-05-22 |

The firm will return or destroy all of it, and certify that in writing, within ten business days of the program's request or of contract end. This letter does not answer the ISSM's questions on PT-2029-01, which remain open (`tools/pentest/pentest.yaml`).

## 3. EMU-2030-01 Execution Log and Report

The execution log is delivered with this letter on 2030-06-26, 21 days after its due date. The campaign report is not delivered with it. The firm commits to deliver it by 2030-07-10, and it has missed earlier dates under C28.

The campaign ran inside the window of 2030-05-04 to 2030-05-22 under ROE-EMU-2030-01 (`evidence/DE-1.2.2/delivery-emulation-scope.md`). No stop condition was reached. The firm revoked its test application and ended all access at 2030-05-22 17:00Z.

Every time in the table is given in UTC. "Seen" is the firm's belief from what it could observe from outside, never a reading of KESTREL's telemetry. The repository names no account or workstation for the consenting test engineer. This record therefore names them by role, and the log carries the identifiers the program issued.

| Technique | Start | Host | Account | Action | Believed seen |
|---|---|---|---|---|---|
| T1566.001 | 2030-05-05 09:12Z | The consenting test engineer's VDI session | The consenting test engineer's account | A document lure with a link to a credential capture page, delivered to the engineer's mailbox and opened at 09:40Z | No. The mail was delivered, the document opened, and nothing was quarantined or blocked |
| T1078 | 2030-05-07 14:36Z | The firm's operator host, outside the boundary, signing in to Entra ID | The consenting test engineer's account | Sign-in with the harvested credential from a location the account had never used | Yes, in part. The harvested password stopped working at 2030-05-08 08:05Z. The firm cannot tell whether a detection or a routine reset caused that |
| T1550.001 | 2030-05-07 14:52Z | The firm's operator host, through Entra ID | The consenting test engineer's account | User consent to the firm's test application, then use of its tokens to read the engineer's mail and files, last on 2030-05-21 | No. The tokens kept working after the 2030-05-08 password reset, and the consent was never revoked during the window |

## Observations for the Program

- The threat landscape lists T1566.001 for TA-01 (`tools/risk/landscape.yaml`), but the coverage statement holds no entry for it (`infra/detection/coverage.yaml`). The firm cannot say what detection the program expected for the lure.
- The coverage statement calls T1078 covered and T1550.001 partial, both on an asserted basis. The firm's observations suggest the consent persistence went unanswered, which only KESTREL's telemetry can confirm.
- The earliest action is 52 days old at delivery. The firm cannot judge whether KESTREL still retains the Entra ID sign-in and consent records for that period.
- The firm accepts that its late answers left supplier finding SCRM-28 open, due 2030-07-31 (`tools/suppliers/suppliers.yaml`).
