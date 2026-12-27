# SCA-2030-06: The SCA's Answers on Closures, 2030-Q2 Determinations, and the Forward Schedule

> **Notional system.** KESTREL is fictional. This record shows what an assessor's answers to a program's closure, determination, and scheduling requests hold.

| Field | Value |
|---|---|
| Party | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti (notional) |
| Assessors | Imogen Thrale, data center and fleet, and Anselm Varga, cloud and identity (both notional) |
| Record date | 2030-06-30, on the demo clock |
| Delivered to | The government AO and Marcus Oyelaran, ISSM |
| Answers | The ISSM's requests of 2030-06-13 (POAM-2030-010), 2030-06-26 (POAM-2030-028 and the 2030 assessor review), 2030-06-27 (the SCTM closures), and 2030-06-29 (the cycles due 2030-06-30) |
| Basis | The repository as it stands on 2030-06-30. No live system was examined and no person was interviewed |

## 1. Summary

| Item | Result |
|---|---|
| 1a. POAM-2030-004 closure | Accepted |
| 1a. POAM-2030-011 closure | Not accepted |
| 1b. SCTM rows behind SAR-2030-007 and ASR-2030-01-F06 (POAM-2030-008) | Accepted |
| 1b. SCTM rows behind ASR-2030-01-F10 (POAM-2030-030) | Accepted |
| 1c. POAM-2030-026 correction, first part of ASR-2030-01-F02 | Accepted |
| 1d. ASR-2030-01-F07 on the two re-verified closures | Partly accepted. Answered for POAM-2030-004, not for POAM-2030-011 |
| 1d. ASR-2030-01-F13 | Partly accepted. Revised, not withdrawn |
| 2. 2030-Q2 key management determination | Delivered. Six controls Satisfied, SC-23 Other Than Satisfied |
| 2. 2030-Q2 privileged access determination | Delivered. All six controls Satisfied |
| 3a. 2030-Q3 key and privileged access cycles | Accepted, due 2030-09-30 |
| 3b. Year 2 family assessment | Accepted, assessor named, due 2031-06-30 |
| 3c. Delivery dates for the cycles due 2030-06-30 | Set. Two delivered in this record, and two committed for 2030-07-24 |

This record raises one new finding, ASR-2030-02-F01, Low, due 2030-07-15. It also revises ASR-2030-01-F13, Low, now due 2030-07-31. The branch reports three of its own misses in Section 6.

## 2. Closure Acceptances

### 2.1 POAM-2030-004: Accepted

The branch accepts the closure, effective on this record's date. The item's two milestones rest on dated restore tests that predate the 2030-04-30 closure. The source repository restored on 2030-03-12, the data lake on 2030-03-19, and the registry met its objective on its re-test of 2030-04-09 (`infra/backup/restore-tests/2030-Q1.yaml`, `infra/backup/restore-tests/2030-Q2.yaml`). The other nine systems restored between 2030-04-14 and 2030-04-28, and the reconciliation is `infra/backup/poam-2028-002-reconciliation.md`.

The branch already judged CP-9 on these artifacts in ASR-2030-01. The monthly review the closure cites, `evidence/RK-1.8.2/2030-04.md`, was filed on 2030-05-31 and says so in its own text. The branch does not rely on it. The acceptance rests on the restore records, which the ISSO's re-verification read directly.

### 2.2 POAM-2030-011: Not Accepted

The item's one milestone has two parts. The first is to review each hardening waiver before it expires. The second is to keep the node benchmark running under the compensating controls while a renewal is decided.

The first part is now shown. Board decision CCB-2027-199 of 2030-03-05 appears in the decision log, the waiver register, and four records dated in March 2030 (`tools/github/wiki/Configuration-Control-Board-Decision-Log.md`, `infra/policy/hardening/waivers.yaml`, `evidence/AP-2.16.2/2030-Q1.md`, `evidence/GV-1.5.3/2030-03.md`). The branch read the waiver register as pending during fieldwork. The repository holds no history that dates when each of these records was written on the demo clock, so the branch accepts the decision log as the register of record.

The second part is not shown. The only record that states the weekly kube-bench runs since 2030-01-01 is `evidence/RK-1.8.2/2030-03.md`. That review was filed on 2030-05-31 and cites "the job's Splunk records" as notional, with no run record behind it. The compliance schedule says kube-bench JSON from each node pool reaches the compliance store (`infra/compliance/schedule.yaml`, surface `containers`). No dated extract of those results is filed. `evidence/AP-2.16.2/2030-Q2.md` repeats the statement without a source.

The ISSO's re-verification checked the same reconstructed review, so it does not add an independent source for the benchmark runs. The branch therefore does not accept the closure. CM-6 stays Other Than Satisfied under revised finding F13 in Section 2.5.

### 2.3 SCTM Rows Behind SAR-2030-007, ASR-2030-01-F06, and ASR-2030-01-F10: Accepted

The branch read SCTM 0.103 in `docs/05-sctm/index.md`, dated 2030-06-29, and the closure record `evidence/GV-5.9.2/sctm-corrections-2030-06.md`.

| Check | What the branch found |
|---|---|
| Dated revision lines on the re-tagged records | Present, each dated 2030-06-10 by Kendra Voss, in `evidence/ID-1.2.1/README.md`, `ID-1.2.2`, `ID-1.2.3`, `ID-4.4.3`, `NE-2.8.1`, and `NE-2.8.2`. Each keeps the original work date |
| AC-17(4), IA-8, and IA-8(1) rows | Implemented, each linking the re-tagged records |
| AC-18(1) row | Implemented, linking NE-2.8.1 and NE-2.8.2, with the datalinks named as KESTREL's only wireless |
| Future tense in Implemented rows | None. The branch counted 352 Implemented rows and found no row that says will or shall |

The four F06 controls now rest on records that show when each claim was added. The branch accepts both closures and moves AC-17(4), AC-18(1), IA-8, and IA-8(1) to Satisfied for the purpose of F06. F10 is answered.

Two points do not change the result. First, F06 also recommended that the completeness check fail a control that stays missing past one cycle, and no record shows that change. Second, Tomás Herrera inspected the rebuilt matrix on 2030-06-27, two days before SCTM 0.103 was issued. The closure record should name the build it inspected. The branch carries both as observations O-1 and O-2 in Section 7.

### 2.4 POAM-2030-026 Correction, First Part of ASR-2030-01-F02: Accepted

The correction `evidence/AP-3.5.1/2029-correction.md`, filed 2030-06-26, states that the ISSM scoped PT-2029-01 and approved ROE-2029-01 on 2028-12-30. The pentest register points to it beside PT-2029-01 (`tools/pentest/pentest.yaml`). The original cycle record stays as written, which is the right way to correct it.

The provider's signed acceptance of 2028-12-30 corroborates the date (`evidence/AP-3.5.1/delivery-rules-of-engagement.md`). That delivery does not itself state the approval date, so the correction's claim rests on the register entry. No record shows a second approval on 2029-02-20. The first part of F02 is answered. The second part, the AI red team's scoping, stays open under POAM-2030-026, milestone 2, due 2030-07-31.

### 2.5 The Branch's Reading of ASR-2030-01-F07 and F13

**F07, on the two closures.** F07 is answered for POAM-2030-004 and not for POAM-2030-011, for the reasons in Sections 2.1 and 2.2. The second part of F07, the split source references, is answered by POAM-2030-028, milestone 1, since `tools/poam/check.py` now tests sources for the split. The check also fails a closure whose evidence path does not exist. F07 stays open only for POAM-2030-011.

**F13, revised.** The program contested F13 on 2030-06-14. The branch withdraws the part that found the renewal unrecorded. It keeps the part that found the fix not verified, since no record shows the weekly benchmark running from 2030-01-01.

| Field | Value |
|---|---|
| Finding | ASR-2030-01-F13, Revision 1 |
| Controls | CM-6 |
| Severity | Low |
| Weakness | No filed record shows the weekly kube-bench job running on the node pools from 2030-01-01 under waiver HW-001 |
| Recommended corrective action | File a dated extract of the kube-bench results from the compliance store for each week from 2030-01-01, then have an ISSO outside the Platform Team verify POAM-2030-011 against it |
| Recommended route | Reopen POAM-2030-011 |
| Due | 2030-07-31 |

## 3. New Finding

### ASR-2030-02-F01: The two re-verification records for POAM-2030-028 disagree

| Field | Value |
|---|---|
| Controls | CA-5 |
| Severity | Low |
| Basis | Records that contradict each other |
| Owner | Security Team (ISSM) |
| Recommended route | Correct POAM-2030-028 and its two records, no new item needed |
| Due | 2030-07-15, with the C14 re-verification |

**Weakness.** Two records claim the same milestone. `evidence/GV-5.7.3/c11-item-5-restore-reverification.md` says Kendra Voss re-verified POAM-2030-004 and Priya Raman re-verified POAM-2030-011 on 2030-06-24, and that the paths went to the SCA that day. `evidence/CO-2.2.3/poam-2030-028-verification.md` says Priya Raman verified both on 2030-06-26, and that the paths went to the SCA on 2030-06-26. The POA&M records milestone 2 done on 2030-06-26 (`tools/poam/poam.yaml`).

Two further points sit in the same item. Kendra Voss confirmed POAM-2030-028's closure on 2030-06-28, although she first verified POAM-2030-011's closure in March. She therefore confirmed a record that checks her own earlier verification. Also, the item's weakness names only the split source references. It omits the unsupported closures, which are the larger part of F07.

**Recommended corrective action.** Record one account of who re-verified each closure and on what date, and mark the other record as superseded. Have the closure confirmed by an ISSO who verified neither POAM-2030-011 nor POAM-2030-004. Add the unsupported closures to the item's weakness by a dated correction.

## 4. The 2030-Q2 Determinations

The branch delivers both determinations in this record on 2030-06-30. That is two days after the date the ISSM asked for and on the calendar's due date, so neither cycle slipped. The method is examination of the quarter's operating records, with the branch's April and May fieldwork for ASR-2030-01, which examined and tested the same controls. No live test in the quarter is recorded, so none is claimed.

### 4.1 quarterly-keys-2030-Q2, Imogen Thrale

| Control | Determination | Basis |
|---|---|---|
| SC-8 | Satisfied | ASR-2030-01 fieldwork, with `infra/crypto/check_tls.py` passing, and the datalink records NE-2.8.1 and NE-2.8.2. No record shows a change in the quarter |
| SC-8(1) | Satisfied | The same records, with FIPS 140-3 modules named for each path |
| SC-12 | Satisfied | The key tier review of 2030-04-08 (`evidence/DA-3.3.2/2030.md`) kept all four tiers, after the March reviews of DA-2.5.1 and DA-2.5.2 |
| SC-12(1) | Satisfied | Escrow in place (DA-3.5.1 to DA-3.5.3). No rehearsal was due in the quarter |
| SC-13 | Satisfied | Only validated modules named, and `infra/crypto/check_inventory.py` passed in fieldwork. See observation O-3 on CNSA 2.0 |
| SC-17 | Satisfied | Certificate issuance and renewal under DA-3.9.1, and the provider authorization check of 2030-04-06 (`evidence/GV-5.12.3/2030-Q2.md`) |
| SC-23 | Other Than Satisfied | Session cookies stay unbound in seven applications, under POAM-2029-002 for Confluence and POAM-2030-027 for the other six (TPF-2030-001) |

### 4.2 quarterly-privileged-2030-Q2, Anselm Varga

| Control | Determination | Basis |
|---|---|---|
| AC-6(1) | Satisfied | The backup platform review of 2030-06-20 matched every role and safe member to the register (`evidence/RC-2.1.1/2030-Q2.md`) |
| AC-6(2) | Satisfied | The privileged vault review instance of 2030-04-04 to 2030-04-16 kept each account on a recorded reason (`infra/identity/access-reviews/privileged-vault-2030-Q2.yaml`) |
| AC-6(5) | Satisfied | Every access review instance closed on time (`evidence/ID-1.9.4/2030-Q2.md`), and `infra/identity/check_privileged.py` showed no standing access in fieldwork |
| AC-6(9) | Satisfied | The AMP reconciliations of April, May, and June found no variance (`evidence/ID-5.2.1/2030-04.md`, `2030-05.md`, `2030-06.md`) |
| AC-6(10) | Satisfied | The break-glass test of 2030-06-13 passed every check (`evidence/ID-4.6.5/2030-Q2.md`) |
| IA-2(1) | Satisfied | Phishing-resistant MFA for privileged accounts as built (ID-2.1.1), with the krbtgt and managed account rotations of 2030-04-20 on schedule (`evidence/ID-1.5.4/2030-H1.md`) |

No new finding comes from either cycle. This delivery meets POAM-2030-010's third milestone. Whether the item closes is the program's decision.

## 5. Forward Schedule

| Cycle | Result | Assessor | Opens | Due | Terms |
|---|---|---|---|---|---|
| quarterly-keys-2030-Q3 | Accepted | Imogen Thrale (notional) | 2030-07-01 | 2030-09-30 | Examination of the quarter's records, and a live retry of the TPF-2030-001 cookie replay on any application whose measure is applied by then |
| quarterly-privileged-2030-Q3 | Accepted | Anselm Varga (notional) | 2030-07-01 | 2030-09-30 | Examination of the quarter's records, and a live break-glass observation booked through the ISSM |
| year-2-2030 | Accepted | Rafaela Duquesne (notional), configuration and supply chain assessor | 2030-07-01 | 2031-06-30 | CM, SI, RA, SA, SR, MA, and MP, under SAP-2029-01-R1 until its re-approval due 2030-12-23 |

Rafaela Duquesne reports through the lead assessor to the government AO. She holds no role in KESTREL's design, build, or operation. Her assessment is the independent pass over the quarterly change tier the ISSOs self-assess.

The year 2 scope already carries known gaps. CM-2(7) had no evidence record at the 2030-05-29 quality review (`tools/evidence/quality.yaml`). CM-6 carries revised F13, and SI-2 carries ASR-2030-01-F14 under POAM-2030-007. Each will be found Other Than Satisfied unless its record is filed before the branch examines it.

The year 2 cycle opens before SAP-2029-01's re-approval date, so the approved revision governs it. The branch will send the annual revision for the AO's approval by 2030-12-23, so the second half of year 2 is not left without an approved plan.

### Delivery Dates for the Cycles Due 2030-06-30

Five cycles fall due on 2030-06-30. Four belong to the SCA. The fifth, quarterly-change-2030-Q2, belongs to the ISSOs, and the branch sets no date for it.

| Cycle | Assessor | Delivery |
|---|---|---|
| quarterly-keys-2030-Q2 | Imogen Thrale | Delivered 2030-06-30, in Section 4.1 |
| quarterly-privileged-2030-Q2 | Anselm Varga | Delivered 2030-06-30, in Section 4.2 |
| year-1-2029 | Anselm Varga | Committed for 2030-07-24, 24 days late |
| year-1-sc-2029 | Imogen Thrale | Committed for 2030-07-24, 24 days late |

No fieldwork record for either year 1 family cycle exists in the repository. The branch will draw on the ASR-2030-01 determinations for the controls that review held, and examine the rest. Both dates fall inside the program's 30-day slip threshold. However, SAP-2029-01-R1 requires the branch to report any delivery that falls short by ten working days. Both will, so the branch reports them to the government AO and the ISSM in this record. If either is not delivered by 2030-07-30, the ISSM reports it in the next authorization status report.

## 6. The Branch's Own Misses

The branch reports three misses of its own, so the program does not carry them as its own.

1. The branch did not answer the program's F13 contest by 2030-06-14, the date the response set. This record is the answer, sixteen days late.
2. The branch committed on 2030-03-27 to confirm the 2030-Q1 determinations against the quarter's operating records by 2030-04-30. It filed no separate confirmation. The ASR-2030-01 fieldwork examined the same controls in April and May, and the 2030-Q1 records filed since show no change. The 2030-Q1 determinations therefore stand, and no reissue is needed.
3. The ISSM asked the branch to say by 2030-06-20 whether the 2030-06-28 date for the Q2 determinations could not be met. The branch did not send that notice, and delivered two days after the requested date.

## 7. Observations

| ID | Observation |
|---|---|
| O-1 | ASR-2030-01-F06 recommended that the completeness check fail a control missing past one cycle. No record shows the change in `tools/evidence/completeness.py` |
| O-2 | The POAM-2030-030 closure of 2030-06-27 inspected a rebuilt matrix that was issued as SCTM 0.103 on 2030-06-29. The closure record should name the build it inspected |
| O-3 | The CNSA 2.0 signing key wave was re-dated to mid-2030 (SAR Observation O-4). No 2030 record shows it under way. The branch will ask for its status in the 2030-Q3 key cycle |

## 8. What This Record Does Not Decide

This record does not close any POA&M item. The program records each closure, reopening, and correction. Whether PT-ASR-2030-01 counts toward CA-8 stays the government AO's question. Tern Point Security Testing answers separately for its own engagements.
