> **Notional system.** KESTREL is fictional. This page stands in for KESTREL's record of the SCA's Security Assessment Plan, which the SCA holds in eMASS. The [assessment calendar](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml) and the [recorded scope](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/sap-scope.yaml) hold the record, and a check in the Validate infrastructure workflow holds both to these rules.

# KESTREL Security Assessment Plan

This page sets out how the SCA's Security Assessment Plan is written, reviewed, approved, and revised for KESTREL. It carries out the design decisions for the Security Assessment Plan (`RK-1.5`) in the [Risk section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/12-risk.md). The plan records how each control will be assessed, never what an assessment found. Findings belong to the Security Assessment Report (`RK-1.6`).

**NIST Control Mapping:** CA-2 (partial), held through RK-1.5. Assessor selection and the assessment itself stay with Control Assessment Scheduling and Annual Security Review, under the [Compliance Program Plan](Compliance-Program-Plan), Section 2.

| Field | Value |
|---|---|
| Plan | SAP-2029-01, written by the SCA and held in eMASS |
| Delivered | 2028-12-15 |
| Scope reviewed | 2028-12-17, by Marcus Oyelaran, ISSM, and Jordan Ellery, PMO ISSE |
| Approved | 2028-12-18, by the government AO on the SCA's recommendation |
| Governs | The ATO assessment from 2029-01-02 to 2029-05-31, and every calendar cycle that opens before its re-approval |
| Latest revision | SAP-2029-01-R1, the annual revision, delivered 2029-12-21 and approved with four conditions by the government AO on 2029-12-23 |
| Re-approval due | 2030-12-23 |
| Full text | SAP-2029-01-R1 as approved, re-furnished by the SCA on 2030-08-28 at the ISSM's request and filed in [`evidence/RK/RK-1/RK-1.5/RK-1.5.3/delivery-sap-2029-01-r1.md`](https://github.com/jessestarkey/Kestrel/blob/main/evidence/RK/RK-1/RK-1.5/RK-1.5.3/delivery-sap-2029-01-r1.md). The copy changes no approval or re-approval date. It follows the SABER's Security Assessment Plan template, and its appendix's [SCTM crosswalk](https://github.com/jessestarkey/Kestrel/blob/main/evidence/RK/RK-1/RK-1.5/RK-1.5.3/sap-2029-01-r1-crosswalk.md) places every control in the recorded scope in the focus area sections that assess it |

---

## 1. Plan Development and Authoring

*Traces to RK-1.5.1.*

**Who writes it.** The SCA writes the plan for each assessment cycle, since the plan states how the SCA will reach its determinations. The SCA reports to the government AO, outside the program manager's reporting line, so KESTREL does not set its methods. The ISSM supplies the inputs, namely the SCTM, the monitoring results for the cycle's controls, and access to the evidence repository.

**Scope from the SCTM.** The plan's control list is the SCTM's, never a second copy. It holds every control KESTREL implements in whole or in part, and the inherited controls, which the SCA assesses by reviewing each provider's authorization package under Inherited Control Validation (`GV-5.12`). The scope the reviewers saw is recorded in `sap-scope.yaml`, so any later change in the SCTM shows as a diff rather than an argument.

**Environments.** The plan covers five environments. First, the IL5 landing zone, its hub, every spoke, and the AKS clusters. Second, the data center's ACI fabric, KVM hosts, data lake, and management segments. Third, the alternate processing site. Fourth, the fleet, reached only through a spare aircraft's equipment on the bench, a spare ground control station, and the simulator. Fifth, the AI models, through each model's evidence annex and testing of the deployed configuration in ML Dev/Test.

**Procedures.** Every catalog control uses its NIST SP 800-53A Rev 5 procedure, and the SCA records whether it examines, interviews, or tests. The SCA wrote local procedures only for SR-11(3) and SA-9(5), the two controls the CCSD's tailoring adds. A procedure the SCA would reject is settled while the plan is written, since a rejected procedure found during fieldwork is a deferred scoping argument.

**Team and roles.** The SCA's team has four roles: a lead assessor, a cloud and identity assessor, a data center and fleet assessor, and an AI assessor. The lead assessor owns the plan, the determinations, and the SAR. Every role reports through the SCA to the government AO.

**Phases.** The ATO window opens with examination and interviews on 2029-01-02. Testing opens on 2029-04-30, once Phase 3's build is ready for it, and ends with the window on 2029-05-31. The check fails a plan whose phases leave a gap in that window.

---

## 2. Plan Review and Approval

*Traces to RK-1.5.2.*

**Review against the SCTM.** The ISSM and the PMO ISSE review the delivered plan's scope against the SCTM before it goes to the AO. They confirm that every control KESTREL implements and every inherited control is in scope, and that each environment is reachable on the dates the phases give. The ISSM then records the reviewed scope with `check_assessments.py --record-scope`.

**Approval before fieldwork.** The government AO approves the plan on the SCA's recommendation, before any assessment activity it governs begins. Approval after fieldwork starts does not meet CA-2, so the check fails a plan approved on or after the day its first phase or any governed cycle opens. SAP-2029-01 was delivered on 2028-12-15, reviewed on 2028-12-17, and approved on 2028-12-18, ahead of the window's opening on 2029-01-02.

<!-- assessment-plan:start -->
| Plan | Author | Delivered | Reviewed | Approved by the AO | Re-approval due | Governs |
|---|---|---|---|---|---|---|
| SAP-2029-01 | The Security Control Assessor (SCA) | 2028-12-15 | 2028-12-17 | 2028-12-18 | 2030-12-23 | ato-2029, and 21 calendar cycles opening before re-approval |

| Phase | Opens | Ends |
|---|---|---|
| Examine and interview | 2029-01-02 | 2029-04-29 |
| Test | 2029-04-30 | 2029-05-31 |

The recorded scope holds 372 controls KESTREL implements in whole or in part and 45 inherited controls, as the SCTM shows them today. Local procedures cover SR-11(3) and SA-9(5), which the CCSD's tailoring adds.

Revision SAP-2029-01-R2 was requested on 2030-08-31, with the SCA's delivery due 2030-09-30 and the AO's answer due 2030-10-22. Assess the KESTREL portion of four controls the plan reviewed as inherited, and the controls SABER 2.0's Phase 5 work completes before reauthorization. Until it is approved, the recorded scope above includes the change it names.
<!-- assessment-plan:end -->

---

## 3. Plan Periodic Review and Revision

*Traces to RK-1.5.3.*

**Cadence.** The AO re-approves each plan within twelve months of its last approval. An approved plan governs every calendar cycle that opens before its re-approval date. The check fails when any cycle opening within the next 90 days has no approved plan governing it, so a lapse shows a quarter ahead.

**Triggers.** The SCA revises the plan sooner on any of three triggers:

1. The AO retailors the control set. Retailoring reaches the plan through the SCTM, so the check fails as soon as the SCTM's scope differs from the recorded scope.
2. A change meets a reauthorization trigger that needs reauthorization or notification, as the [Ongoing Authorization](Ongoing-Authorization) page lists them.
3. A previous cycle's report shows a procedure that could not produce a determination, such as a control failed for want of evidence.

**Recording a revision.** Each revision names its trigger and the record behind it, and the AO approves it again. When the scope changed, the ISSM records the new scope for that revision. The previous report is the main input, since a control failed for want of evidence usually signals a procedure defect rather than a control defect. Thus a current SCTM turns each revision into a diff of what changed.
