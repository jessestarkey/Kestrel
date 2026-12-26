# Cyber Readiness Inspection Results: KESTREL, CRI-2030-014

> **Notional system.** KESTREL is fictional. This record shows what a cyber readiness inspection report holds.

| Field | Value |
|---|---|
| Inspection | CRI-2030-014 (notional) |
| Report date | 2030-05-24 |
| From | A notional cyber readiness inspection team acting under JFHQ-DODIN direction |
| Team lead | Lt Col Adaeze Brennan, inspection team lead (notional) |
| To | Dana Whitfield, KESTREL program manager |
| Copy | Marcus Oyelaran, ISSM, and the government AO |
| On-site period | 2030-04-15 to 2030-04-19 |
| Out-brief | 2030-04-19 |
| Overall result | Marginal |
| Revision | Re-checked against the program's records of 2030-01-08 to 2030-04-30, with the report date kept. Section 7 lists each change |

## 1. Overall Result

KESTREL's overall result is Marginal. The CSSP alignment and the evidence repository are sound, and each passed its checks when we ran them. However, the program could not show STIG or ACAS results for any asset it has built, and its directive register stops in April 2028. Additionally, it tested for six months on an authorization that had ended, which the government AO has since ratified as a lapse. The program's records for the AO's new conditions close that finding, but they do not raise the result. A Satisfactory result needs configuration and directive compliance demonstrated, not designed.

Our first judgment rested on the program's repository as its records ran to 2029-12-31. During the on-site week, the program furnished the government AO's decision on IATT-2028-EXT, dated 2030-01-08 (`evidence/GV-5.7.4/decision-iatt-2028-ext.md`). We then re-checked every finding against the program's records dated 2030-01-08 to 2030-04-30. We count a record only if it was furnished by its evidence due date or was in the repository we read on site, so it is dated on or before 2030-04-19. A record that first appears after 2030-04-19, or that carries no date, does not count toward this report.

## 2. How We Inspected

We worked in three steps. First, we read the advance evidence against the four criteria areas in the notification. Second, we ran the program's own checks ourselves and compared their output to the records. Third, we compared the published wiki pages to the structured records behind them.

The checks we ran were these, and each passed on the committed records:

- `tools/evidence/check.py` reported 1171 records agreeing with the board, the clock, and the SADD claims, with a 1095-day retention lock.
- `tools/evidence/completeness.py` reported the open collection gaps that finding CRI-2030-014-F04 records.
- `tools/authorization/check.py` reported the IATT as ending 2029-06-30, with two conditions carried by an extension request under review. On re-check, the program changed this check under condition C10, as finding CRI-2030-014-F01 records.
- `tools/cssp/check.py` reported six functions matched in the IRP and the feed terms matched to Splunk.
- `tools/ccb/check.py` reported 229 open board conditions.
- `infra/vpmp/check_records.py` reported three directives tracked to their own dates.

## 3. Findings

| ID | Criterion | Severity | Evidence path | Corrective action required | Due |
|---|---|---|---|---|---|
| CRI-2030-014-F01 | Authorization (DoDI 8510.01, CA-6) | CAT II | `tools/authorization/iatt.yaml`, `evidence/GV-5.7.4/decision-iatt-2028-ext.md`, `evidence/GV-5.10.3/2029-Q4.md`, `evidence/GV-1.4.3/2029-06.md`, `evidence/GV-1.5.3/2029-12.md`, `evidence/GV-5.7.4/c10-lapse-record.md`, `evidence/GV-5.7.3/c6-open-board-conditions.md`, `evidence/GV-5.7.3/c4-open-conditions-report.md` | Furnish the records that meet the AO's conditions C10 and C6: the lapse recorded and the check corrected, and every open board condition listed with its component's test traffic standing. Met on records dated 2030-01-15 to 2030-04-07, and closed on this report | 2030-06-07, closed 2030-05-24 |
| CRI-2030-014-F02 | Configuration and vulnerability compliance (CMP Section 4, CM-6, RA-5) | CAT II | `evidence/DI-3.1.2/README.md`, `evidence/DI-3.1.2/dc-dns-01-rhel9-stig.cklb`, `evidence/CO-1.2.1/README.md`, `evidence/DI-5.4.1/README.md` | File a current STIG checklist and credentialed ACAS result for each built asset, and enter each open CAT I or CAT II on the POA&M | 2030-07-31 |
| CRI-2030-014-F03 | Directive compliance (VPMP Section 6, SI-5) | CAT II | `infra/vpmp/directives.yaml`, `evidence/DI-4.8.8/README.md`, `tools/github/wiki/Vulnerability-and-Patch-Management-Plan.md` | Reconcile the register against every IAVM notice and tasking order issued since 2028-05-01, recording each one's applicability and compliance | 2030-06-28 |
| CRI-2030-014-F04 | Evidence management (CO-1.3.3 procedure, Continuous Monitoring Plan Section 4) | CAT III | `evidence/CO-1.3.3/2029-Q3.md`, `evidence/CO-1.3.3/2029-Q4.md`, `tools/evidence/completeness.py`, `evidence/GV-5.8.4/attestation.md`, `docs/07-poam/kestrel-poam.oscal.json` | File a dated evidence record, or a dated revision of an existing one, for AC-17(4), AC-18(1), IA-8, and IA-8(1), and show the `year-1-2029` completeness report with none missing | 2030-06-28 |
| CRI-2030-014-F05 | Record currency (the IATT page's stated role as the eMASS decision, CMP Section 3) | CAT III | `tools/github/wiki/Interim-Authorization-to-Test.md`, `tools/authorization/iatt.yaml`, `tools/github/wiki/Configuration-Management-Plan.md` | Correct the CMP's end-of-support text, and add a check that holds the IATT page to its record. The IATT table itself is corrected | 2030-06-28 |

### CRI-2030-014-F01: Testing ran six months on an ended authorization, and C4 is not shown kept

The interim authorization to test ended on 2029-06-30, when the ATO submission had not been made (`tools/authorization/iatt.yaml`). The ISSM requested extension IATT-2028-EXT on 2029-06-18. The government AO decided it on 2030-01-08, extending the authorization to 2030-05-31 and adding conditions C6 to C10 (`evidence/GV-5.7.4/decision-iatt-2028-ext.md`).

The decision settles the authorization question, and we do not reopen it. It ratifies the testing from 2029-07-01 to 2030-01-07 as testing within the original scope. It also states plainly that the authorization was not continuous and that the period was a lapse. We therefore withdraw the CAT I rating, since an authorization was in force throughout the on-site week.

Even so, the program's own conduct during the lapse remains a finding. First, the ISSM determined that the authorization "stood on its conditions" while the request was pending, and only the AO can make that determination. Second, the authorization check reported "none past due" because it counted a pending request as carrying C4 and C5. Third, the steering committee moved 135 board conditions under C4 to 2030-03-31 (`evidence/GV-1.4.3/2029-06.md`), although C4 is the AO's condition.

The AO's decision confirms the gap these facts leave. It finds no breach of C4, but it states that it cannot confirm C4 was kept across the board log. On the repository we read, 229 board conditions were open and 173 carried the 2030-03-31 date, with no record pairing each with its component's test traffic standing (`evidence/GV-1.5.3/2029-12.md`).

The AO set conditions C10, due 2030-01-18, and C6, due 2030-01-31, to close those gaps. We rated this CAT II because the remaining risk was an unconfirmed condition on test traffic, not an absent authorization.

**Re-check.** The program's records meet the corrective action, and they were in the repository we read on site. First, the C10 record of 2030-01-15 records the lapse in the authorization record and changes the check (`evidence/GV-5.7.4/c10-lapse-record.md`). The check now fails any open condition past its date and any condition that names a request as carrying it. Second, the C6 list of 2030-01-31 covers all 229 open conditions (`evidence/GV-5.7.3/c6-open-board-conditions.md`). It showed 193 of them with no record of their test traffic standing, which confirms the basis of this finding. Third, the data call of 2030-03-14 and the C4 report of 2030-04-07 established each standing and sent every condition open on 2030-03-31 to the AO (`evidence/GV-5.7.3/c4-test-traffic-data-call.md`, `evidence/GV-5.7.3/c4-open-conditions-report.md`).

The finding stands as written, since the conduct it records took place. We accept the closure evidence and close it on this report. However, two limits remain. The data call asked only about test traffic on or after 2030-01-08, so whether C4 was kept during the lapse stays unconfirmed, as the AO's own decision says. Additionally, each standing rests on a team lead's review of Notional access logs, not on a technical control.

### CRI-2030-014-F02: No asset's STIG or ACAS results were furnished

The program designed its hardening well, but it could not show that any built asset meets its STIG. The only checklist in the repository is a February 2027 trial against a Rocky Linux container (`evidence/DI-3.1.2/dc-dns-01-rhel9-stig.cklb`). That trial left 4 rules open and 12 for manual review, and the container marked 362 rules not applicable.

Every live result the records point to is marked Notional. These include the data center servers' ARF results (`evidence/DI-3.1.2/README.md`), the VDI image's SCAP results (`evidence/DI-3.2.1/README.md`), and the compliance status store's hourly results (`evidence/CO-1.2.1/README.md`). The ACAS scan results and the daily patch compliance exports are also Notional (`evidence/DI-5.4.1/README.md`, `evidence/DI-4.8.6/README.md`). The monthly retraining assessments state that ACAS was used, but they attach no result (`evidence/AI-7.1.1/2029-12.md`).

We could not sample a single asset against its checklist on site. Thus requested items E-07, E-08, and E-10 went unanswered. We rated this CAT II rather than CAT I because the hardening roles, the image builds, and the scan schedule are real and checked. The gap is in the results, not in the design.

### CRI-2030-014-F03: The directive register stops in April 2028

The VPMP requires every IAVM notice and tasking order to be recorded, including each one that affects nothing KESTREL runs (`tools/github/wiki/Vulnerability-and-Patch-Management-Plan.md`, Section 6). The register holds three directives, with compliance dates of 2028-03-08, 2028-04-12, and 2028-04-30 (`infra/vpmp/directives.yaml`). It records nothing for the twenty months after.

IAVM notices issue far more often than that. Even a period where none applied would show as not applicable entries. The register's own check passes, because it tests only the entries that exist. As a result, request E-09 returned a register that cannot show directive compliance for the inspection period.

### CRI-2030-014-F04: Four evidence gaps remain open after six months

The first quality review, on 2029-05-30, found no evidence record for AC-17(4), AC-18(1), IA-8, and IA-8(1) in the first annual cycle (`evidence/CO-1.3.3/2029-Q3.md`). The ISSO sent each gap to its owning activity before the cycle opened on 2029-07-01. The 2029-Q4 review records all four still open (`evidence/CO-1.3.3/2029-Q4.md`).

We ran the completeness report for cycle `year-1-2029` ourselves, and it still lists the same four controls with no evidence. The ISSO's review found the gaps on time and routed them correctly. Nevertheless, routing is not closure, and the owning activities have not filed. The cycle closes on 2030-06-30.

**Re-check.** The finding stands. The SCA's assessment found the same gap independently as SAR-2030-007, and POAM-2030-008 holds the correction with a milestone of 2030-03-31. That milestone passed with the item still Ongoing. The Package Accuracy Attestation of 2030-04-14 states that AC-18(1) rests on activities not built and that seven Implemented SCTM rows link no evidence record (`evidence/GV-5.8.4/attestation.md`).

After the on-site week, the program re-tagged three existing records to name AC-17(4), IA-8, and IA-8(1). It also moved AC-18(1) to NE-2.8 in the SCTM, and no evidence record names AC-18(1) yet. We do not count these changes, because none carries a date. Moreover, the records changed are dated 2027-10-24 and 2028-01-29, and each still shows that date with no revision line. A reader cannot tell when the new claim was added, which weakens the evidence it gives. We revised the corrective action to require a dated record or a dated revision.

### CRI-2030-014-F05: Two published pages disagree with their records

The IATT wiki page states that it stands in for the AO's decision in eMASS. Its conditions table still shows C2 and C3 as Open, while the authorization record and the 2029-Q4 status report show both closed on 2029-02-28. Additionally, CMP Section 3 still says the automation controller's PostgreSQL 15 moves by 2028-12-31 under ACC-2028-004. That acceptance closed on 2029-03-16, after the controller moved to PostgreSQL 17 (`tools/risk/acceptances.yaml`).

Neither error changes the system's security. However, a reader of the page an inspector or the AO reads first would see two open conditions that are closed. The program's checks hold most generated pages to their records, and this page is not one of them.

**Re-check.** The finding stands with a narrower scope. The IATT page we read on site shows C2 and C3 closed on 2029-02-28, and its conditions table now carries C6 to C10. CMP Section 3 still says PostgreSQL 15 moves by 2028-12-31 under ACC-2028-004. No check yet holds the IATT page to `tools/authorization/iatt.yaml`, so the same drift can recur.

## 4. Observations

These observations are not findings. They need no corrective action, though the program may act on them.

| ID | Observation | Evidence path |
|---|---|---|
| CRI-2030-014-O01 | The CSSP alignment is sound. The annex matches IRP Section 8, the annual review was held on 2029-05-16 before its date, and the feed has stall alerting at 15 minutes. | `evidence/RS-1.7.1/delivery-cssp.md`, `evidence/RS-1.7.1/2029.md`, `tools/cssp/agreement.yaml` |
| CRI-2030-014-O02 | The CSSP has issued no directive in nineteen months. That is possible, but the program should confirm it with the CSSP at the 2030 annex review. | `tools/cssp/agreement.yaml`, `evidence/RS-1.7.1/2029.md` |
| CRI-2030-014-O03 | The evidence repository design is strong. It has a locked three-year retention floor, append-only roles, and a check that ties each record to its board issue and claimed controls. The storage account and filing job runs themselves are Notional. | `evidence/CO-1.3.1/README.md`, `evidence/CO-1.3.2/README.md`, `infra/policy/evidence-retention.yaml` |
| CRI-2030-014-O04 | The SCA's Security Assessment Report and Risk Assessment Report were late from 2029-05-31, and two SCA quarterly cycles slipped. Revised on re-check: the SCA delivered the SAR on 2030-02-13 and the RAR on 2030-03-06, so this delay no longer bears on the program. | `tools/github/wiki/Authorization-to-Operate.md`, `evidence/GV-5.10.3/2029-Q4.md`, `evidence/RK-1.6.1/delivery-sar.md` |
| CRI-2030-014-O05 | The ASD STIG register is empty because no first-party application is fielded. Its monthly reviews are correct, but they confirm nothing until the first release is fielded. | `infra/policy/asd-stig/register.yaml`, `evidence/AP-5.2.2/2029-11.md` |
| CRI-2030-014-O06 | POAM-2028-004 has slipped from its original 2028-04-30 threat model dates to a 2030-06-15 completion. Two milestones on POAM-2028-005 passed before it was re-dated. Both stay tracked, but repeated re-dating weakens the milestones as commitments. Revised on re-check: POAM-2028-005 moved its completion to 2030-05-31, and POAM-2028-004 took its ninth slip. Each slip was now reported to the AO before the milestone's date, as condition C8 requires. | `docs/07-poam/kestrel-poam.oscal.json`, `evidence/GV-5.7.3/c8-slip-reports.md` |
| CRI-2030-014-O07 | The extended authorization ends on 2030-05-31 unless the ATO decision comes first. Revised on re-check: the program submitted package PKG-2030-01 on 2030-04-15, meeting condition C7, and the attestation discloses the SCTM rows F04 concerns. The package's own evidence record still carries placeholder date, issue, and board fields, so it is not yet complete. | `evidence/GV-5.8.3/README.md`, `evidence/GV-5.8.3/pkg-2030-01.yaml`, `evidence/GV-5.8.4/attestation.md` |

## 5. Requested Evidence Not Supplied

| Request | What the repository held | Effect |
|---|---|---|
| E-01 | The IATT and the pending extension request. The AO's decision of 2030-01-08 was furnished during the on-site week, after the 2030-03-15 due date | F01 re-judged on it, and its severity lowered to CAT II |
| E-02 | Board conditions with a 2030-03-31 date at first read. On re-check, the C6 list of 2030-01-31 and the C4 report of 2030-04-07 were in the repository we read on site | F01 closure evidence, and the condition status at on-site start is now judged |
| E-07 | One 2027 container trial checklist, and no checklist for a built asset | Basis for F02 |
| E-08 | No ACAS result for any asset, since every scan result is Notional | Basis for F02 |
| E-09 | A register with three directives, the last due 2028-04-30 | Basis for F03 |
| E-10 | The report code and its test exports, with no live report | Basis for F02 |
| E-12 | The annual review's statement that no stall exceeded 15 minutes, with no 90-day feed health record | Not a finding, since the annual review covers it, but the team could not verify it directly |

## 6. Next Steps

The program records each finding in the POA&M through CO-3.2.3, with this report as the source instrument. It sends the closure evidence for each finding to the team lead by its due date. We retire a finding on our own record only after we accept that evidence. A finding still open at the next inspection returns as a repeat finding.

The program may contest a finding in writing to the team lead by 2030-06-14. It should state the record that contradicts the finding.

## 7. Revision Notes

| Item | Re-check result | Note |
|---|---|---|
| F01 | Kept, CAT II, closed on this report | The C10, C6, and C4 records dated 2030-01-15 to 2030-04-07 meet the corrective action. Whether C4 was kept during the lapse stays unconfirmed |
| F02 | Kept, unchanged | No STIG checklist or ACAS result for a built asset appears in the spring records |
| F03 | Kept, unchanged | `infra/vpmp/directives.yaml` still records nothing after April 2028 |
| F04 | Kept, corrective action revised | The SCA found the same gap, POAM-2030-008 missed 2030-03-31, and the later re-tags carry no date |
| F05 | Kept, scope narrowed | The IATT table is corrected, the CMP text is not, and no check holds the page to its record |
| O01 to O03, O05 | Kept, unchanged | Nothing in the spring records bears on them |
| O04 | Revised | The SAR and the RAR arrived on 2030-02-13 and 2030-03-06 |
| O06 | Revised | Both items slipped again, each reported in advance under C8 |
| O07 | Revised | The package went in on 2030-04-15, and its evidence record is incomplete |
| Overall result | Kept, Marginal | F02 and F03 are unchanged, and they decide the result |

Lt Col Adaeze Brennan (notional)
Inspection team lead, notional cyber readiness inspection team
