# Security Assessment Report: KESTREL ATO Assessment

> **Notional system.** KESTREL is fictional. This record shows what an independent assessor's Security Assessment Report for an ATO assessment holds.

| Field | Value |
|---|---|
| Report | SAR-2029-01, under Security Assessment Plan SAP-2029-01 and its revision SAP-2029-01-R1 |
| Party | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti, with Anselm Varga, Imogen Thrale, and Teodor Lindqvist (all notional) |
| Fieldwork | 2029-01-02 to 2029-05-31, then AI testing from 2030-01-07 to 2030-01-25 and confirmation against the current build from 2030-01-15 to 2030-02-06 |
| Build assessed | The repository as of 2029-12-31 on the demo clock, SCTM and SSP version 0.101 |
| Delivery date | 2030-02-13, two days before the expected date, and eight and a half months after the original due date of 2029-05-31 |
| Delivered to | The government AO, Dana Whitfield as program manager and system owner, ISSM Marcus Oyelaran, PMO ISSE Jordan Ellery, and the risk owners the risk register names |
| Handling | CUI. It describes how KESTREL can be attacked |

## 1. Summary

The branch assessed all 417 controls in the plan's scope, the 368 KESTREL implements in whole or in part and the 49 it inherits. 396 are satisfied and 21 are other than satisfied. The 21 rest on 11 new findings, 3 High, 3 Medium, and 5 Low, and on 4 weaknesses already on the POA&M.

Most of KESTREL is built as its SSP describes, and the program's recurring records show its controls running on schedule. Three gaps stand out. No penetration test has ever reported. No AI use case has completed testing and Certification to Field. Twelve systems, among them the source repository and the artifact registry, have no backup in place.

A wider limit sits under many satisfied determinations. They rest on configuration held as code and verified by the program's checks. 159 of them also cite evidence records with items still to confirm on a live system, and SAR-2030-005 covers that gap once rather than failing each control.

## 2. Scope

The scope is the SCTM's, as `tools/compliance/sap-scope.yaml` recorded it for SAP-2029-01-R1 on 2029-12-21. The ISSM and the PMO ISSE reviewed it against the SCTM that day. It covers the IL5 cloud, the data center, the alternate site, the fleet through a spare aircraft's equipment, a spare ground control station, and the simulator, and the AI models through their records and ML Dev/Test.

Inherited controls were assessed through each provider's authorization, under the AO's acceptance terms. Controls the SADD claims beyond the set, such as SC-26 and CA-8(2), are outside the scope and carry no determination here.

## 3. Methods

- **Examine.** For every control, the assessor read its SCTM row, each evidence record it links, and the cycle records filed through 2029-12-31. A determination rests on what those records show, not on the narrative alone.
- **Interview.** Assessors spoke with the owners the records name, through the ISSM. This report cites a record wherever an interview only confirmed it.
- **Test.** The branch re-ran all 863 commands of the program's Validate infrastructure workflow on a copy of the repository at its 2029-12-31 state. 852 passed. 11 failed for reasons in the branch's copy, not the program's. The copy lacked the compliance-trestle and jsonschema libraries, so the OSCAL checks could not run. Its Windows checkout turned line endings into CRLF so the Contrast manifests compared as stale, and three commands read files that earlier workflow steps produce outside Python. One test hit the runner's time limit and passed when re-run alone. The branch re-rendered the Contrast manifests and found them identical apart from line endings. No check failed on its own terms. These checks test the configuration as code, not the running system.
- **Live tests.** No live test result is recorded in the evidence repository. This report therefore rests no determination on a live test the records do not show. The six non-AI live tests named under condition 2 remain open, and the branch reported that shortfall to the AO and the ISSM on 2030-02-03 under its slip-reporting term.
- **AI.** The AI determinations come from the AI testing results of 2030-01-28. No live adversarial suite ran, since no detection model has a signed candidate.
- **Changed controls.** Each of the 54 controls on the condition 2 list was re-examined against the current build by the method that list gives. The YAML marks each one.

The branch's own 2029 working papers sit in eMASS (notional). This report states as evidence only what the program's repository records show, and every evidence path below is a repository path.

## 4. Results by Control Family

| Family | Assessed | Satisfied | Other than satisfied | Of them inherited | Findings and POA&M items |
|---|---|---|---|---|---|
| AC, Access Control | 44 | 43 | 1 | 0 | POAM-2029-001 |
| AT, Awareness and Training | 7 | 7 | 0 | 0 | None |
| AU, Audit and Accountability | 26 | 26 | 0 | 0 | None |
| CA, Assessment, Authorization, and Monitoring | 14 | 9 | 5 | 0 | SAR-2030-001, SAR-2030-003, SAR-2030-009 |
| CM, Configuration Management | 32 | 29 | 3 | 0 | SAR-2030-005, SAR-2030-010, SAR-2030-011 |
| CP, Contingency Planning | 35 | 33 | 2 | 0 | SAR-2030-004 |
| IA, Identification and Authentication | 26 | 25 | 1 | 1 | POAM-2029-001 |
| IR, Incident Response | 20 | 20 | 0 | 1 | None |
| MA, Maintenance | 12 | 12 | 0 | 0 | None |
| MP, Media Protection | 9 | 9 | 0 | 0 | None |
| PE, Physical and Environmental Protection | 26 | 26 | 0 | 24 | None |
| PL, Planning | 8 | 7 | 1 | 0 | SAR-2030-007 |
| PM, Program Management | 24 | 23 | 1 | 10 | SAR-2030-008 |
| PS, Personnel Security | 10 | 10 | 0 | 9 | None |
| PT, PII Processing and Transparency | 11 | 11 | 0 | 4 | None |
| RA, Risk Assessment | 12 | 10 | 2 | 0 | POAM-2028-004, POAM-2028-005, SAR-2030-002 |
| SA, System and Services Acquisition | 23 | 20 | 3 | 0 | POAM-2028-004, POAM-2028-005, SAR-2030-002, SAR-2030-011 |
| SC, System and Communications Protection | 31 | 30 | 1 | 0 | POAM-2029-002 |
| SI, System and Information Integrity | 32 | 31 | 1 | 0 | SAR-2030-006 |
| SR, Supply Chain Risk Management | 15 | 15 | 0 | 0 | None |
| **Total** | **417** | **396** | **21** | **49** | |

The YAML gives every control's determination and its one-line basis.

## 5. Findings

| ID | Controls | Severity | Finding | Evidence | Recommended corrective action | Owner | Due |
|---|---|---|---|---|---|---|---|
| SAR-2030-001 | CA-8, CA-8(1), CA-2(2) | High | No penetration test has reported. Full test PT-2029-01 passed its window of 2029-02-05 to 2029-02-23 and its report date of 2029-03-09 with no delivery, and external test PT-2029-02 was never scheduled. | `tools/pentest/pentest.yaml`, `evidence/AP-3.5.1/README.md` | Obtain the PT-2029-01 report under contract C28, or re-procure the test, so a full test of production reports in time for the package due 2030-04-15 under IATT condition C7. If it cannot, send the further extension request by 2030-04-16 under C9 rather than submit without it. Schedule the external test, and correct the SCTM status of CA-8 and CA-8(1) until a test reports. | Marcus Oyelaran, ISSM | 2030-04-15 |
| SAR-2030-002 | SA-11, RA-9 | High | No AI model has a robustness, out-of-distribution, privacy, or poisoning result, AI red team RT-2029-01 has not reported since its 2029-09-14 due date, and no AI use case has completed Certification to Field. | `tools/ai/robustness.yaml`, `tools/ai/certification.yaml`, `tools/pentest/red-team.yaml`, `evidence/AI-5.7.1/2029.md` | Sign a candidate for each detection model and run its suites, obtain the red team report, and take each use case through Certification to Field before it enters operational use. Supply the model evidence annex for the package. | Ingrid Solberg, ML lead, with Jordan Ellery, PMO ISSE | Before each use case enters operational use |
| SAR-2030-003 | CA-5 | Medium | Five AI Cyber T&E findings passed their due dates with no POA&M item: JBF-2029-001 and JBF-2029-002 on 2029-08-01, and INJF-2029-001 to INJF-2029-003 on 2029-09-30. | `tools/ai/jailbreak.yaml`, `tools/ai/injection.yaml`, `tools/poam/poam.yaml` | Open a POA&M item for each finding, or take it to the Risk Acceptance Process, and add T&E registers to the sources the POA&M consistency review reads. | Marcus Oyelaran, ISSM | 2030-02-28 |
| SAR-2030-004 | CP-9, CP-10 | High | The backup coverage baseline lists 12 of 29 systems as planned, with no backup job, including the source repository and the artifact registry on the four-hour objective and the mission data lake. POAM-2028-002 was closed with its GitLab and Artifactory backup milestone recorded as met, which the baseline contradicts. | `infra/backup/coverage.yaml`, `infra/backup/jobs.yaml`, `docs/06-ssp/10-recovery.md`, `tools/poam/poam.yaml` | Build and bind the twelve planned backups, and restore-test each against its objective. Put the source repository, the artifact registry, and the mission data lake in place and tested by 2030-04-15, so the package carries them. Reconcile POAM-2028-002 with the baseline, and reopen it if the milestone was not met. | Owen Pritchard, Platform Team lead | 2030-04-30 |
| SAR-2030-005 | CM-4(2) | Medium | Live confirmation that designs work as built is outstanding at scale. 173 board conditions are re-dated to 2030-03-31, most of them live confirmations, and 384 of 1,171 evidence records list items still to confirm on a live system. IATT condition C4 stays open, and the government AO could not confirm on 2030-01-08 that it was kept across the board log. | `tools/github/wiki/Configuration-Control-Board-Decision-Log.md`, `tools/authorization/iatt.yaml`, `tools/risk/register.yaml`, `the AO decision on IATT-2028-EXT of 2030-01-08` | Close the live confirmations for every component that will carry production traffic, ranked by mission criticality, and open a POA&M item for those that miss 2030-03-31, alongside the C6 list and the C4 report to the AO by 2030-04-07. RISK-2028-011 already tracks the risk without a POA&M item. | Ruth Castellanos, chief engineer, as board chair | 2030-03-31 |
| SAR-2030-006 | SI-2 | Low | Fleet fix FP-2029-001 still reads scheduled for the 2029-06-05 baseline window with no load record, and nothing records the December 2029 baseline window. | `infra/vpmp/fleet-patches.yaml`, `evidence/DI-4.8.5/README.md` | Record whether FP-2029-001 was loaded on the spare station, and record each later baseline window with its post-window checks. | Fleet Operations, with Kendra Voss, ISSO | 2030-02-28 |
| SAR-2030-007 | PL-2 | Low | The SCTM marks a control Implemented once its outcomes reach Done on the board, even where the records show it has not run. CA-8 and CP-9 read Implemented, AC-18(1) and CM-2(7) rest on activities not built, and seven Implemented rows link no evidence record. | `docs/05-sctm/index.md`, `tools/sctm/build.py` | Set status from the operating record as well as the board, correct the rows named, and link evidence for every Implemented row before the package is compiled. | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-03-31 |
| SAR-2030-008 | PM-14 | Low | The internal audit program (CO-3.1) is not built, and no audit of a governing plan has run. | `docs/05-sctm/index.md`, `docs/03-sadd/13-compliance.md` | Agree the first audit schedule with the parent organization's internal review office, and run the first plan audit. | Marcus Oyelaran, ISSM | 2030-06-30 |
| SAR-2030-009 | CA-2 | Medium | The ATO assessment slipped more than eight months, every SCA calendar cycle since 2029-07-01 went unassessed until 2030-Q1, and Annual Security Review (CO-2.3) is not built. The branch caused the first two. | `tools/compliance/assessments.yaml`, `evidence/RK-1.5.3/delivery-sca-annual-revision.md`, `evidence/CO-2.2.3/2029-Q4.md` | The branch delivers the 2030-Q1 determinations under condition 3, holds each later cycle to its calendar date, and reports any slip under its own term. The program builds Annual Security Review with the branch before the year 2 cycle opens on 2030-07-01. | Colette Marchetti, the SCA, with Marcus Oyelaran, ISSM | 2030-07-01 |
| SAR-2030-010 | CM-6 | Low | Waiver HW-001 lapsed from 2029-09-30 to 2029-12-31, so the weekly kube-bench node benchmark stayed suspended for that quarter. It is the second lapse, after 2029-02-28 to 2029-04-05, and both renewals came only after the waiver had lapsed. | `infra/policy/hardening/waivers.yaml` | Review each waiver before it expires, and keep the benchmark running under the compensating controls while a renewal is decided. | Owen Pritchard, Platform Team lead | 2030-03-31 |
| SAR-2030-011 | CM-6(2), SA-5 | Low | The SCTM's own gap register lists CM-6(2) and SA-5 as resting only on narrow outcomes, so no system-wide owner responds to unauthorized setting changes or holds system documentation. No model card version is published. | `docs/05-sctm/index.md`, `tools/ai/model-cards.yaml` | Name a system-wide owning outcome for each control in the SADD gap register, and claim it there. | Jordan Ellery, PMO ISSE | 2030-04-30 |

## 6. Weaknesses Already on the POA&M

These five controls are other than satisfied on weaknesses the program had already found. The branch confirmed each item against its sources and does not restate them as new findings. RISK-2028-003 to RISK-2028-006 carry their risk.

| POA&M item | Controls | Status | Severity | Scheduled completion | What the assessor found |
|---|---|---|---|---|---|
| POAM-2028-004 | SA-15, RA-3 | Delayed | Medium | 2030-06-15 | Eight slips. Ten products still run without a reviewed design gate. |
| POAM-2028-005 | SA-15, RA-3 | Delayed | Medium | 2030-03-31 | Eleven Confluence findings open. ACC-2029-003 was refused. |
| POAM-2029-001 | IA-3, AC-3 | Ongoing | Low | 2030-05-31 | The shared home NFS share admits any host that reaches its endpoint. |
| POAM-2029-002 | SC-23 | Ongoing | Low | 2030-05-31 | The Confluence session cookie is not bound to its device. |

## 7. Observations

These do not make a control other than satisfied, but the AO should see them.

- **O-1.** The IATT ended on 2029-06-30. The government AO decided IATT-2028-EXT on 2030-01-08, extending it to 2030-05-31 and ratifying 2029-07-01 to 2030-01-07 as a lapse. The ATO package is due 2030-04-15 under C7, and the AO will decide within 30 days of a complete package.
- **O-2.** The KESTREL-Logging privileged safe ran without its approver from 2029-08-14 until the monthly reconciliation found it on 2029-08-29 (AMPV-2029-006). The record does not say whether anyone retrieved the credential in that window.
- **O-3.** ACC-2029-001 and ACC-2029-002, for the two agents that hold all three composition legs, have waited on the government AO since 2029-05-21. The planning agent route check is not built.
- **O-4.** The CNSA 2.0 signing key wave moved from the end of 2029 to mid-2030, leaving six months of margin before the code signing deadline (evidence/DA-3.2.2/2029.md).
- **O-5.** The ML stage cluster is not built, so AI rollback rehearsals run in ML Dev/Test (evidence/AI-6.6.1/README.md).
- **O-6.** RISK-2028-010 stays Moderate. An injection that changes only an answer raises no detection.
- **O-7.** ACC-2028-006 runs to 2030-03-31 on its first extension, and a second goes to the government AO.

## 8. Coverage and Procedures

Every control in the recorded scope has one determination, and no control outside it has one. No catalog procedure failed to produce a determination. The AI test procedure, however, could reach only an examination result, because it keys on a deployed configuration and no candidate exists. The branch takes that to the plan's procedure-defect trigger, and proposes a revision that ties AI testing to each signed candidate.

## 9. Factual Accuracy and Distribution

The branch sent the draft to the ISSM on 2030-02-07 for the factual accuracy check the SIP sets. Any correction the ISSM returns is issued as an addendum carrying both positions, and no determination changes without new evidence. The report goes into the package through Authorization Package Compilation, due to the AO on 2030-04-15 under IATT condition C7, and each finding goes to the POA&M or the Risk Acceptance Process as the POA&M procedure requires.

## 10. The Branch's Own Delay

This report was due on 2029-05-31. The branch moved its AI assessor away in April 2029, did not fill the role, and did not tell the AO or the ISSM. That silence, and a term that held back named assessors until the ATO decision, left the report and every SCA cycle since 2029-07-01 waiting. SAR-2030-009 records this against CA-2, and the branch owns it.
