> **Notional system.** KESTREL is fictional. This page stands in for the ATO package checklist and decision workflow in eMASS. The [package plan](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.yaml) and the [adjudication log](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/adjudication.yaml) hold the record, and a check in the Validate infrastructure workflow holds both to these rules.

# KESTREL Authorization to Operate

This page sets out how KESTREL submits its ATO package and tracks the government AO's review to a decision. It carries out the design decisions for the Authorization to Operate (ATO) Process (`GV-5.7`) in the [Governance section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md). The authorization to operate is recorded in the [authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/ato.yaml), which holds its conditions. The interim authorization to test, which this decision ended, stays recorded on its [own page](Interim-Authorization-to-Test).

**NIST Control Mapping:** CA-6 (partial) and PM-10 (partial), held through GV-5.7.

| Field | Value |
|---|---|
| Decision sought | Authorization to operate |
| Authorizing official | The government AO |
| ATO assessment | 2029-01-02 to 2029-05-31, by the SCA, with its AI testing from 2030-01-07 to 2030-01-25. The SAR came on 2030-02-13 and the RAR on 2030-03-06 |
| Submission | 2030-04-15, through eMASS, by Marcus Oyelaran, ISSM, as PKG-2030-01, meeting condition C7 of the AO's decision on IATT-2028-EXT. The first planned date, 2029-06-16, passed without a submission, since the SCA had not delivered the SAR or the RAR |
| Completeness | Not complete, the AO's staff answered on 2030-05-06 in the decision on IATT-2028-EXT2, ten working days after the 2030-04-22 due date. Four shortfalls: R-1 and R3, the penetration test, item 6 and R2, the SCTM rows, R-2, the restore tests, and R-3, the live confirmations |
| Status | **Authorized with conditions** on 2030-08-30 as ATO-2030, ending 2031-08-31. [The decision](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-2030.md). The AO had deferred the package as submitted on 2030-05-31 as ATO-2029. [That decision](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md) |
| Addendum | Sent 2030-07-31 under condition C11, found complete with exceptions in the decision of 2030-08-30 |
| Interim authorization to test | Ended on 2030-08-30 by ATO-2030. The AO refused a further interim authorization |
| Reauthorization | Package due 2031-07-15, with the year-2-2030 SCA report under A20, for a decision by 2031-08-29 |

---

## 1. Package Submission

*Traces to GV-5.7.1.*

**The AO's requirements.** The government AO's staff stated what the package must hold, and the ISSM recorded each requirement in the package plan. Each artifact in the plan names the requirements it answers. The check fails when a requirement has no artifact or an artifact answers nothing the AO asked for.

**Where each artifact comes from.** Authorization Package Compilation (`GV-5.8`) assembles the package once the SCA's Security Assessment Report and the Risk Assessment Report arrive. Each artifact names the outcome that produces it and when it must be ready. Where the SIP sets that outcome a target, the artifact cannot be ready before it. Every artifact must be ready before the planned submission, which reaches the AO 14 days before the decision.

**Nothing superseded.** Before submission, the ISSM records each artifact as packaged, with the SHA-256 digest of each source file at that moment. The check then fails any artifact whose source changed afterwards, since the package would carry a superseded version. The ISSM either repackages the artifact or records why the change does not bear on the decision. The submission waits until every artifact is packaged and the PMO ISSE has signed the Package Accuracy Attestation, after the last artifact was packaged.

**What the AO received.** Once submitted, a manifest records the package ID, the date, and every source file's digest, so the submission can be reproduced as the AO received it. The sources then move on with the system, and the check holds the manifest to the digests recorded at packaging instead. The attestation names each known gap the submission lists, with the requirement or POA&M item it leaves short.

<!-- package:start -->
**Submission:** through eMASS by Marcus Oyelaran, ISSM, planned for 2030-04-15, for the decision on 2030-05-31. Status: submitted. It was first planned for 2029-06-16, for the decision on 2029-06-30. That date passed without a submission, recorded on 2029-06-17: the SCA has not delivered the Security Assessment Report or the Risk Assessment Report. The government AO's decision of 2030-01-08 on IATT-2028-EXT set the new dates, and RK-1.6 and RK-1.7 delivered before the submission. It was submitted on 2030-04-15 as PKG-2030-01, recorded in its manifest. The attestation discloses 5 known gaps: GAP-2030-01, no penetration test of production has reported, so the package carries none, GAP-2030-02, the CCSD Section 1 revision listing the DNS threat feed and the paging service awaits the AO's approval, GAP-2030-03, four SCTM rows overstate their status, and seven Implemented rows link no evidence record, GAP-2030-04, the backup work SAR-2030-004 asks for runs to 2030-04-30, after packaging, so the package refers to its results under infra/backup/, GAP-2030-05, no AI use case is certified, so the model evidence annex shows every one out of operational use.

| Artifact | Answers | Produced by | Ready by | Packaged |
|---|---|---|---|---|
| System Security Plan, in OSCAL and readable form | R1, R2 | GV-5.3, System Security Plan (SSP) | 2029-06-15 | 2030-04-10 |
| Security Control Traceability Matrix | R1, R2 | GV-5.9, Security Controls Traceability Matrix (SCTM) | 2029-06-15 | 2030-04-10 |
| Security Assessment Report, with the SCA's AI testing results and the program's response | R1, R3 | RK-1.6, Security Assessment Report (SAR) | 2029-05-31 | 2030-04-10 |
| The SCA's condition 2 confirmations and condition 3 determinations, with the program's responses | R1, R15 | RK-1.6, Security Assessment Report (SAR) | 2030-03-31 | 2030-04-10 |
| Risk Assessment Report, with the program's review response | R1, R4 | RK-1.7, Risk Assessment Report (RAR) | 2029-06-09 | 2030-04-10 |
| Plan of Action and Milestones | R1, R5 | RK-1.8, Plan of Action and Milestones (POA&M) | 2029-06-15 | 2030-04-10 |
| Categorization and Control Selection Document | R1, R6 | GV-5.4, Categorization and Control Selection Document (CCSD) | 2029-06-15 | 2030-04-10 |
| Security Architecture and Design Document | R1 | GV-5.1, Security Architecture and Design Document (SADD) | 2029-06-15 | 2030-04-10 |
| Continuous Monitoring Plan | R1, R7 | CO-2.1, Continuous Monitoring Plan (ConMon) | 2029-06-15 | 2030-04-10 |
| Incident Response Plan | R1, R7 | RS-4.1, Incident Response Plan (IRP) | 2029-06-15 | 2030-04-10 |
| Contingency Plan | R1, R7 | RC-4.1, Contingency Plan (CP) | 2029-06-15 | 2030-04-10 |
| Interconnection agreements and the ports, protocols, and services matrix | R1, R8 | GV-5.6, System Interconnection Agreements (ISA/MOU/MOA) | 2029-06-15 | 2030-04-10 |
| Privacy Impact Assessment | R1, R9 | CO-4.2, Privacy Impact Assessments (PIA) | 2029-06-15 | 2030-04-10 |
| Hardware, software, and model inventories | R1, R10 | DI-1.1, Asset Inventory and Discovery | 2029-06-15 | 2030-04-10 |
| Inherited provider authorizations | R1, R11 | GV-5.12, Inherited Control Validation | 2029-06-15 | 2030-04-10 |
| The open board conditions on the submission date | R1, R16 | GV-5.7, Authorization to Operate (ATO) Process | 2030-04-10 | 2030-04-10 |
| Package Accuracy Attestation | R1, R12, R14 | GV-5.8, Authorization Package Compilation | 2029-06-15 | 2030-04-14 |
| Model evidence annex | R1, R13 | AI-6.1, Validation Report Review | 2029-06-15 | 2030-04-10 |

| Requirement | What the AO requires |
|---|---|
| R1 | The package is submitted through eMASS under KESTREL's system record, with every artifact uploaded as a separate file |
| R2 | The SSP and the SCTM are submitted in OSCAL JSON as well as in a readable form, and the two agree |
| R3 | The SCA's Security Assessment Report covers every control the SCTM lists as implemented in whole or in part |
| R4 | The Risk Assessment Report states the residual risk of each open weakness the SAR found |
| R5 | The POA&M holds every weakness the SAR found that is not accepted, exported from eMASS in OSCAL |
| R6 | The CCSD is the version the AO approved, with any later change approved too |
| R7 | The governing plans are current, namely the Continuous Monitoring Plan, the IRP, and the CP |
| R8 | Every interconnection has its agreement and every port, protocol, and service is registered |
| R9 | The privacy impact assessment covers every collection of personal information |
| R10 | The hardware, software, and model inventories match the deployed system |
| R11 | Each inherited provider's authorization is current, with the controls KESTREL inherits |
| R12 | The PMO ISSE attests that the package matches what was built |
| R13 | Each AI model in scope carries its test and evaluation evidence |
| R14 | No artifact in the package has been superseded since it was packaged |
| R15 | The SAR carries the condition 2 confirmations, and the package carries the SCA's condition 3 determinations |
| R16 | The list of open board conditions on the submission date |
<!-- package:end -->

---

## 2. Adjudication Tracking

*Traces to GV-5.7.2.*

**From submission to decision.** Each decision moves from not submitted, to under review once the package reaches the AO, to determined once the AO records a decision. The ISSM records each move in the adjudication log on the day it happens in eMASS.

**Requests for information.** The AO or the SCA may ask for more information during review. The ISSM logs each request with who asked, when, and what, then logs the answer and where it is filed. KESTREL answers within five days of receipt, and the check fails a request left open longer.

**The terms of the decision.** Once determined, the log records the decision type, its duration, its conditions, the inherited common controls the AO accepted, and any residual risk the AO carries. Each inherited acceptance names a provider the assessment calendar relies on. Each residual risk names a granted entry in the Risk Acceptance Process. The conditions move to the authorization record, where ATO Condition/POA&M Closure Tracking follows each one to closure.

**The interim authorization to test.** The log holds the interim authorization to test and its extensions too, pointing to its record rather than copying its terms. The check holds the two in step. A slipped submission is replanned only on an extension the AO has determined, never on a request still under review.

**A deferred decision.** The AO may defer a decision on the package as submitted, neither granting nor denying it. The log then records the deferral's date and record, the addendum the AO waits on, and the date the AO now decides by. The authorization record carries that date, and the check fails a deferral whose addendum falls due after it. The decision goes back under review once the addendum arrives.

**The deferral of 2030-05-31.** The AO deferred ATO-2029 because AGG-1 of RAR-2029-01 stays High in the flight safety and keys tier. No hands-on penetration test of production has reported, and no live confirmation has closed. The AO credited the boundary design and the attestation's disclosure of its own gaps, and found that the record shows design, not operation.

The addendum reaches the AO by 2030-07-31 and adds to PKG-2030-01 rather than replacing it. It holds ten items: the hands-on test report, the reissued RAR, the 26 flight safety and keys confirmations, the corrected SCTM, and the re-verified restore tests. It also holds C2 met, the AO's decision on the full Continuous Monitoring Plan, and current STIG and ACAS results for the flight safety and keys assets. The last two items are the C14 re-verification of closures and a reissued Package Accuracy Attestation.

An ATO granted on the addendum will exclude every AI use case from operational use until it holds a Certification to Field record. It will also carry R-4 and R-6 of the RAR as terms, and carry POAM-2030-006 as a condition.

**The decision of 2030-08-30.** The government AO authorized KESTREL to operate with conditions for one year, to 2031-08-31, as ATO-2030. The term is short because of the inaccurate reports the AO found under the interim authorization. The AO accepts a Moderate aggregate risk only for the scope with exclusions E1 to E9 and hold point H1.

| Term | What it holds | Where it is recorded |
|---|---|---|
| Exclusions E1 to E9 | Every AI use case in operational use, both agents in production, and the model withdrawal job. The spare aircraft as a production asset, fleet restoration, and the onboard runtime. Confluence for production content, flows F12 and F13, and flow F7 for analyst and partner sessions | `ato.yaml`, exclusions |
| Hold point H1 | No fielded aircraft, live mission, or fielded release runs until the AO releases it in writing, on the ISSM's request once A3 to A6 are met | `ato.yaml`, hold points |
| Accepted risk | AGG-1, TPF-2030-001, ASR-2030-04-F02, RISK-2028-003, and PT-2030-01-F01 and F02, each Moderate and each only to its date | `ato.yaml`, accepted risk, and the risk register |
| Conditions A1 to A20 | Each with its owner and dates. A7, A14, and A15 are standing terms to 2031-08-31 | `ato.yaml`, conditions, held by `check_ato.py` |

<!-- adjudication:start -->
| Decision | Type | Status | Submitted | Determined or expected | Ends | RFIs, open of total |
|---|---|---|---|---|---|---|
| IATT-2028 | Interim authorization to test | Determined | 2028-02-03 | 2028-02-04 | 2029-06-30 | 0 of 0 |
| IATT-2028-EXT | Extension of the interim authorization to test | Determined | 2029-06-18 | 2030-01-08 | 2030-05-31 | 0 of 0 |
| ATO-2029 | Authorization to operate | Deferred | 2030-04-15 | Deferred 2030-05-31, expected 2030-08-30 | Set by the decision | 0 of 0 |
| IATT-2028-EXT2 | Further extension of the interim authorization to test | Determined | 2030-04-15 | 2030-05-06 | 2030-08-31 | 0 of 0 |
| ATO-2030 | Authorization to operate | Determined | 2030-04-15 | 2030-08-30 | 2031-08-31 | 0 of 0 |
<!-- adjudication:end -->
