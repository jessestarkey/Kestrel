> **Notional system.** KESTREL is fictional. This page stands in for the ATO package checklist and decision workflow in eMASS. The [package plan](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.yaml) and the [adjudication log](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/adjudication.yaml) hold the record, and a check in the Validate infrastructure workflow holds both to these rules.

# KESTREL Authorization to Operate

This page sets out how KESTREL submits its ATO package and tracks the government AO's review to a decision. It carries out the design decisions for the Authorization to Operate (ATO) Process (`GV-5.7`) in the [Governance section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md). The interim authorization to test is recorded on its [own page](Interim-Authorization-to-Test), and its conditions are tracked there.

**NIST Control Mapping:** CA-6 (partial) and PM-10 (partial), held through GV-5.7.

| Field | Value |
|---|---|
| Decision sought | Authorization to operate |
| Authorizing official | The government AO |
| ATO assessment | 2029-01-02 to 2029-05-31, by the SCA |
| Planned submission | 2029-06-16, through eMASS, by Marcus Oyelaran, ISSM. The date passed without a submission, since the SCA has not delivered the SAR or the RAR |
| Decision expected | Not set. The ISSM sets new dates once the SAR and the RAR arrive, and has asked the government AO to extend the interim authorization to test |
| Status | The package is planned. Nothing is packaged or submitted until the SCA delivers its reports |

---

## 1. Package Submission

*Traces to GV-5.7.1.*

**The AO's requirements.** The government AO's staff stated what the package must hold, and the ISSM recorded each requirement in the package plan. Each artifact in the plan names the requirements it answers. The check fails when a requirement has no artifact or an artifact answers nothing the AO asked for.

**Where each artifact comes from.** Authorization Package Compilation (`GV-5.8`) assembles the package once the SCA's Security Assessment Report and the Risk Assessment Report arrive. Each artifact names the outcome that produces it and when it must be ready. Where the SIP sets that outcome a target, the artifact cannot be ready before it. Every artifact must be ready before the planned submission, which reaches the AO 14 days before the decision.

**Nothing superseded.** Before submission, the ISSM records each artifact as packaged, with the SHA-256 digest of each source file at that moment. The check then fails any artifact whose source changed afterwards, since the package would carry a superseded version. The ISSM either repackages the artifact or records why the change does not bear on the decision. The submission waits until every artifact is packaged and the PMO ISSE has signed the Package Accuracy Attestation.

<!-- package:start -->
**Submission:** through eMASS by Marcus Oyelaran, ISSM, planned for 2029-06-16, for the decision on 2029-06-30. Status: planned. The planned date passed without a submission, recorded on 2029-06-17: the SCA has not delivered the Security Assessment Report or the Risk Assessment Report. The ISSM sets a new date once RK-1.6 and RK-1.7 deliver, and request IATT-2028-EXT asks the government AO to extend the interim authorization to test meanwhile.

| Artifact | Answers | Produced by | Ready by | Packaged |
|---|---|---|---|---|
| System Security Plan, in OSCAL and readable form | R1, R2 | GV-5.3, System Security Plan (SSP) | 2029-06-15 | Not yet |
| Security Control Traceability Matrix | R1, R2 | GV-5.9, Security Controls Traceability Matrix (SCTM) | 2029-06-15 | Not yet |
| Security Assessment Report | R1, R3 | RK-1.6, Security Assessment Report (SAR) | 2029-05-31 | Not yet |
| Risk Assessment Report | R1, R4 | RK-1.7, Risk Assessment Report (RAR) | 2029-06-09 | Not yet |
| Plan of Action and Milestones | R1, R5 | RK-1.8, Plan of Action and Milestones (POA&M) | 2029-06-15 | Not yet |
| Categorization and Control Selection Document | R1, R6 | GV-5.4, Categorization and Control Selection Document (CCSD) | 2029-06-15 | Not yet |
| Security Architecture and Design Document | R1 | GV-5.1, Security Architecture and Design Document (SADD) | 2029-06-15 | Not yet |
| Continuous Monitoring Plan | R1, R7 | CO-2.1, Continuous Monitoring Plan (ConMon) | 2029-06-15 | Not yet |
| Incident Response Plan | R1, R7 | RS-4.1, Incident Response Plan (IRP) | 2029-06-15 | Not yet |
| Contingency Plan | R1, R7 | RC-4.1, Contingency Plan (CP) | 2029-06-15 | Not yet |
| Interconnection agreements and the ports, protocols, and services matrix | R1, R8 | GV-5.6, System Interconnection Agreements (ISA/MOU/MOA) | 2029-06-15 | Not yet |
| Privacy Impact Assessment | R1, R9 | CO-4.2, Privacy Impact Assessments (PIA) | 2029-06-15 | Not yet |
| Hardware, software, and model inventories | R1, R10 | DI-1.1, Asset Inventory and Discovery | 2029-06-15 | Not yet |
| Inherited provider authorizations | R1, R11 | GV-5.12, Inherited Control Validation | 2029-06-15 | Not yet |
| Package Accuracy Attestation | R1, R12, R14 | GV-5.8, Authorization Package Compilation | 2029-06-15 | Not yet |
| Model evidence annex | R1, R13 | AI-6.1, Validation Report Review | 2029-06-15 | Not yet |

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
<!-- package:end -->

---

## 2. Adjudication Tracking

*Traces to GV-5.7.2.*

**From submission to decision.** Each decision moves from not submitted, to under review once the package reaches the AO, to determined once the AO records a decision. The ISSM records each move in the adjudication log on the day it happens in eMASS.

**Requests for information.** The AO or the SCA may ask for more information during review. The ISSM logs each request with who asked, when, and what, then logs the answer and where it is filed. KESTREL answers within five days of receipt, and the check fails a request left open longer.

**The terms of the decision.** Once determined, the log records the decision type, its duration, its conditions, the inherited common controls the AO accepted, and any residual risk the AO carries. Each inherited acceptance names a provider the assessment calendar relies on. Each residual risk names a granted entry in the Risk Acceptance Process. The conditions move to the authorization record, where ATO Condition/POA&M Closure Tracking follows each one to closure.

**The interim authorization to test.** The log holds the interim authorization to test too, pointing to its record rather than copying its terms. The check holds the two in step.

<!-- adjudication:start -->
| Decision | Type | Status | Submitted | Determined or expected | Ends | RFIs, open of total |
|---|---|---|---|---|---|---|
| IATT-2028 | Interim authorization to test | Determined | 2028-02-03 | 2028-02-04 | 2029-06-30 | 0 of 0 |
| IATT-2028-EXT | Extension of the interim authorization to test | Under review | 2029-06-18 | Not set | Set by the decision | 0 of 0 |
| ATO-2029 | Authorization to operate | Not submitted | Not yet | 2029-06-30 | Set by the decision | 0 of 0 |
<!-- adjudication:end -->
