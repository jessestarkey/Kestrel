# Condition 2: Controls Whose Implementation Changed After 2029-05-31

> **Notional system.** KESTREL is fictional. This record shows what an assessor's list of changed controls, with the method that confirms each one, holds.

| Field | Value |
|---|---|
| Party | Colette Marchetti, lead of the Independent Assessment Branch (notional), the SCA, on behalf of the government AO |
| Delivered to | The government AO, and ISSM Marcus Oyelaran |
| Delivery date | 2030-01-14, one day before the due date |
| Answers | Condition 2 of the AO's decision of 2029-12-23 on SAP-2029-01-R1 |
| Prepared by | Colette Marchetti, with Anselm Varga, Imogen Thrale, and Teodor Lindqvist (all notional) |

## What This Delivers

The branch's 2029 fieldwork ended on 2029-05-31, and the program kept building after that date. This list names each control in the SAP's scope whose implementation changed since then. It gives the method that confirms each non-AI determination against the current build before the SAR.

The list holds 54 controls. 40 are non-AI and are confirmed by Anselm Varga, Imogen Thrale, or Colette Marchetti. 14 rest wholly or mainly on AI changes, so Teodor Lindqvist takes them in the AI testing window from 2030-01-07 to 2030-01-25. Where an AI control also has a non-AI part, the table says how that part is confirmed.

## How the Changes Were Found

The branch read the repository's own records, not the program's summary of them. It used four sources.

- **The SCTM.** Version 0.99 of 2029-05-22 was compared row by row with version 0.101 of 2029-12-31. 43 rows changed status or gained evidence records, and no narrative changed.
- **The evidence records.** 55 activity records carry an As of date after 2029-05-31. Batch 19 built 33 of them on 2029-06-22, and batch 20 built 22 between 2029-09-24 and 2029-12-31.
- **The registers.** The branch read the changes made after 2029-05-31 to the configuration and register files under `infra/` and `tools/`. Most record a cycle being run. 11 more controls changed in substance, such as a lapsed waiver, a moved transition date, or a new firewall rule.
- **The repository history.** The commits after the 2029-05-22 batch, for batches 19 and 20, confirm the same set. They add no control the three sources above missed.

51 activities were built on 2029-05-22, nine days before testing closed. They fall inside the 2029 window, so they are not on this list. The branch confirms them with the same re-run of checks described below, since nine days left little time to test them.

## The Methods

- **Examine.** The assessor reads the new or changed record against the current build, as the repository holds it on 2029-12-31.
- **Re-run checks.** The assessor re-runs the program's own checks for the changed artifact, from the Validate infrastructure workflow, on a copy of the repository at its current state. This tests the configuration as code, not the running system.
- **Live test.** The assessor tests the behavior on the system in a window the ISSM books with the Security Team. Any window near a deception asset is booked in advance, as the revision requires.
- **Interview.** The assessor speaks with the owner the record names, through the ISSM.

## The Non-AI Controls

| Control | What changed | Assessor | Methods | How the determination is confirmed |
|---|---|---|---|---|
| AC-4 | Seven mission workload flows gained the Contrast agent port to the TeamServer in security monitoring (infra/network/flows.yaml). | Imogen Thrale | Examine, Re-run checks | Examine the flows added after 2029-05-31, and re-run the flow and PPSM checks. |
| AC-6(1) | A privileged vault safe ran without its approver from 2029-08-14 and was restored on 2029-08-30 (AMPV-2029-006, infra/identity/amp-variances.yaml). | Anselm Varga | Examine, Re-run checks, Live test | Examine AMPV-2029-006 and the 2029-08 and 2029-09 reconciliation records, re-run the AMP reconciliation check, and test that the KESTREL-Logging safe refuses a retrieval with no approver. |
| AU-12 | SCTM status Partially implemented to Implemented, through AI-6.4.1, AI-6.4.2, DE-2.4.6 built from 2029-06-22 to 2029-09-24. | Anselm Varga | Examine, Re-run checks | Examine the APM and risk acceptance event sources, and re-run the logging coverage and source checks. The AI acceptance log (AI-6.4.2) goes to the AI assessor. |
| AU-12(1) | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | Examine the correlated audit trail sources, and re-run the correlation check. |
| AU-12(3) | SCTM status Partially implemented to Implemented, through RS-2.2.4 built on 2029-10-22. | Anselm Varga | Examine, Interview | Examine the incident timeline reconstruction record RS-2.2.4 and how audit scope changes during an incident. Its AI assistance is not in use. |
| AU-2 | SCTM status Partially implemented to Implemented, through DE-1.8.7 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks, Interview | Examine the identity posture scoring events DE-1.8.7 added, and re-run the logging coverage check. |
| AU-3 | SCTM status Partially implemented to Implemented, through DE-2.4.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | Examine the APM telemetry fields DE-2.4.6 added to the logging schema, and re-run the schema and landing zone logging checks. |
| AU-3(1) | SCTM status Partially implemented to Implemented, through DE-2.4.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | As AU-3, for the added APM record content. |
| AU-3(3) | SCTM status Partially implemented to Implemented, through DE-2.4.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | As AU-3, for the centrally managed APM content. |
| AU-6 | SCTM status Partially implemented to Implemented, through DE-1.8.7, DE-3.1.6 built on 2029-09-24. | Anselm Varga | Examine, Live test | Examine the SIEM analysis records, and test in a booked window that an analyst still dispositions every finding the triage playbooks route. |
| AU-6(3) | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | Examine correlation content changed with DE-3.1.6, and re-run the correlation check. |
| AU-6(5) | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | As AU-6(3), for the integrated analysis sources. |
| AU-7 | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | Examine the reduction and reporting searches, and re-run the Splunk view and automation checks. |
| AU-7(1) | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Anselm Varga | Examine, Re-run checks | As AU-7. |
| CA-5 | SCTM evidence added, through RK-1.8.4 built on 2029-06-22. | Colette Marchetti | Examine, Interview | Examine the POA&M consistency review (RK-1.8.4), whose register holds no run, and the monthly milestone reviews of 2029-06 to 2029-12. |
| CM-2 | Seven mission namespaces gained Contrast agent injection, and Contrast Protect runs in production (AP-5.9.1). | Imogen Thrale | Examine, Re-run checks, Live test | Examine the mission namespaces changed for Contrast agent injection, re-run the admission and baseline checks, and test that an unannotated pod is admitted without the agent. |
| CM-6 | Waiver HW-001 lapsed from 2029-09-30 to 2029-12-31 and was renewed after the fact under CCB-2027-194 (infra/policy/hardening/waivers.yaml). | Imogen Thrale | Examine, Re-run checks, Interview | Examine waiver HW-001 and CCB-2027-194, re-run the hardening gate, and interview the Platform Team on the 2029-09-30 to 2029-12-31 lapse. |
| CP-9 | The 2029-09-18 coverage review kept version 2.1, and the three strategy gaps moved to 2030-01-31, 2030-02-28, and 2030-03-31 (infra/backup/coverage.yaml). | Imogen Thrale | Examine, Re-run checks, Interview | Examine the 2029-09-18 coverage review and the three strategy gaps moved to 2030, re-run the coverage and strategy checks, and interview the Platform Team on the twelve planned systems. |
| IA-5(6) | SCTM status Partially implemented to Implemented, through AP-2.1.2 built on 2029-06-22. | Anselm Varga | Examine, Re-run checks | Examine the coding agent security assistant (AP-2.1.2) for any new credential path, and re-run the credential checks. It is not in use. |
| IR-4 | SCTM status Partially implemented to Implemented, through DI-5.5.2, DI-5.5.6, RS-2.2.4, RS-2.5.4, RS-3.7.3 built from 2029-06-22 to 2029-12-28. | Imogen Thrale | Examine, Re-run checks, Interview | Examine automated investigation, live response, cross-incident analysis, and timeline reconstruction (DI-5.5.2, DI-5.5.6, RS-3.7.3, RS-2.2.4), re-run the endpoint response checks, and interview the Security Team. |
| IR-4(1) | SCTM status Partially implemented to Implemented, through DI-5.5.2, DI-5.5.6 built on 2029-12-28. | Imogen Thrale | Examine, Re-run checks, Live test | Test in a booked window that automated investigation runs only within its approved remediation scope on a test host. |
| IR-4(4) | SCTM status Partially implemented to Implemented, through DI-5.5.2, DI-5.5.6 built on 2029-12-28. | Imogen Thrale | Examine, Interview | Examine how live response and automated investigation records reach the incident record. |
| PL-1 | SCTM status Partially implemented to Implemented, through GV-5.3.5 built on 2029-06-22. | Colette Marchetti | Examine | Examine the policy and procedure set that GV-5.3.5 now checks for consistency. |
| PL-2 | SCTM status Partially implemented to Implemented, through GV-5.3.5 built on 2029-06-22. | Colette Marchetti | Examine, Re-run checks | Examine the SSP narrative consistency check (GV-5.3.5) and re-run the SSP and SCTM checks against SSP and SCTM 0.101. |
| PM-6 | SCTM status Partially implemented to Implemented, through CO-1.3.5 built on 2029-06-22. | Colette Marchetti | Examine | Examine the compliance measures CO-1.3.5 adds. Its AI mapping assistant is not in use. |
| RA-3 | SCTM evidence added, through AI-6.5.1, AI-6.5.2, AI-6.5.3 built on 2029-06-22. | Colette Marchetti | Examine, Interview | The model release risk score (AI-6.5.1) is AI. The register and its 2029-Q2 to 2029-Q4 reviews are examined, with POAM-2028-004 and POAM-2028-005. |
| RA-5 | SCTM status Partially implemented to Implemented, through AI-9.9.1, AI-9.9.2, AI-9.9.3, AP-3.2.2, DI-5.4.3 built from 2029-06-22 to 2029-12-31. | Imogen Thrale | Examine, Re-run checks | Examine advanced endpoint hunting (DI-5.4.3) and IAST (AP-3.2.2), and re-run the scanning checks. AI re-testing (AI-9.9.2) goes to the AI assessor. |
| RA-5(2) | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks | As RA-5, for the update of scanned vulnerabilities. |
| RA-5(5) | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks | As RA-5, for privileged access during scans. |
| SC-12 | The 2029 transition plan review re-dated the signing key wave from the end of 2029 to mid-2030 (evidence/DA-3.2.2/2029.md). | Imogen Thrale | Examine, Re-run checks, Interview | Examine the 2029 CNSA 2.0 transition review, which moved the signing key wave to mid-2030, re-run the transition and inventory checks, and interview the Security Team on the margin. |
| SC-13 | The 2029 inventory review updated mitigations and dates (evidence/DA-3.2.1/2029.md). | Imogen Thrale | Examine, Re-run checks | Examine the 2029 cryptographic inventory review (DA-3.2.1) and re-run the inventory and FIPS module checks. |
| SC-7 | The rule base gained the Contrast agent service and a deny rule for decoy addresses (infra/network/rulebase.yaml). | Imogen Thrale | Examine, Re-run checks, Live test | Examine the rule base changes for the Contrast agent service and the decoy deny rule, re-run the rule base and flow checks, and test that a decoy address opens no connection. |
| SI-4 | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks, Live test | Examine endpoint hunting, deception, and SaaS discovery, re-run the detection coverage checks, and test the decoy alert path in a window booked with the Security Team. |
| SI-4(2) | SCTM status Partially implemented to Implemented, through DI-5.4.3, ID-1.6.2 built from 2029-06-22 to 2029-12-31. | Anselm Varga | Examine, Re-run checks | Examine Defender for Cloud Apps discovery (ID-1.6.2) and its daily firewall log upload, and re-run the CASB check. |
| SI-4(5) | SCTM status Partially implemented to Implemented, through DE-1.8.7, DI-5.4.3 built from 2029-09-24 to 2029-12-31. | Anselm Varga | Examine, Re-run checks | Examine the identity posture alerts (DE-1.8.7), and re-run the identity detection check. |
| SI-5 | SCTM status Partially implemented to Implemented, through DE-1.3.7, DE-1.3.8 built on 2029-09-24. | Anselm Varga | Examine, Interview | Examine the AI and agent detection rules (DE-1.3.7). The AI drafting assistant (DE-1.3.8) is not in use. |
| SI-6 | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks | Examine the endpoint security function verification DI-5.4.3 adds, and re-run its check. |
| SI-7(2) | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks | As SI-6, for integrity violation notification. |
| SI-7(5) | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks | As SI-6, for the automated response to integrity violations. |
| SI-7(7) | SCTM status Partially implemented to Implemented, through DI-5.4.3 built on 2029-12-31. | Imogen Thrale | Examine, Re-run checks | As SI-6, for integration of detection and response. |

## The Controls Taken in the AI Testing Window

| Control | What changed | Assessor | Methods | How the determination is confirmed |
|---|---|---|---|---|
| AC-3 | SCTM status Partially implemented to Implemented, through AI-8.15.1, AI-8.15.2, AI-8.15.3, AI-8.4.4 built on 2029-06-22. | Teodor Lindqvist | Examine, Re-run checks | The agent memory scope (AI-8.15.1) is AI. The rest of AC-3 is unchanged since 2029-05-31 and keeps its 2029 determination, apart from POAM-2029-001. |
| AC-6 | As IA-4, with ACC-2029-001 and ACC-2029-002 still undecided. | Teodor Lindqvist | Examine | AI agent grants and composition, under the revision, by examination in production only. The rest of AC-6 is unchanged. |
| AU-6(1) | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Teodor Lindqvist | Examine, Re-run checks, Live test | The AI triage step (DE-3.1.6) is AI. Confirm it returns not-in-use and that analysts triage unaided. |
| CA-7 | SCTM status Partially implemented to Implemented, through AI-9.9.1, AI-9.9.2, AI-9.9.3 built on 2029-06-22. | Teodor Lindqvist | Examine, Re-run checks | Operational AI re-testing (AI-9.9) is AI. The rest of CA-7 is examined through the 2029-06 to 2029-12 cycle records. |
| CM-2(2) | SCTM status Partially implemented to Implemented, through AI-3.2.2 built on 2029-06-22. | Teodor Lindqvist | Examine, Re-run checks | The reproduction register (AI-3.2.2) is AI. Its non-AI baseline automation is unchanged. |
| IA-4 | The agent register gained memory scope and the coding agent security tasks after 2029-05-31 (infra/identity/agents.yaml). | Teodor Lindqvist | Examine | AI agent identities, under the revision, by examination in production only. |
| IA-5 | As IA-4. | Teodor Lindqvist | Examine | AI agent credentials, under the revision, by examination in production only. |
| RA-7 | SCTM status Partially implemented to Implemented, through AI-6.4.1, AI-6.4.2, AI-6.5.1, AI-6.5.2, AI-6.5.3 built on 2029-06-22. | Teodor Lindqvist | Examine, Re-run checks | The AI gate acceptances and release gates (AI-6.4, AI-6.5) are AI. The Risk Acceptance Process is examined through ACC-2028-006 to ACC-2029-004. |
| SA-11 | SCTM status Partially implemented to Implemented, through AI-5.4.1, AI-5.4.2, AP-3.2.2 built on 2029-06-22. | Teodor Lindqvist | Examine, Re-run checks | Poisoning testing (AI-5.4) is AI. IAST (AP-3.2.2) is examined in its stage namespaces and its results job re-run. |
| SA-15 | SCTM status Partially implemented to Implemented, through AI-3.2.2, AI-6.8.1, AI-6.8.2, AI-6.8.3, AI-6.8.4, AP-1.4.6 built on 2029-06-22. | Teodor Lindqvist | Examine, Re-run checks | Reproduction and optimization governance (AI-3.2.2, AI-6.8) are AI. The threat model draft generator (AP-1.4.6) is examined with POAM-2028-004. |
| SC-28(1) | SCTM status Partially implemented to Implemented, through AI-8.11.2 built on 2029-06-22. | Teodor Lindqvist | Examine | Model watermarking (AI-8.11.2) and model artifact encryption are AI. Data-at-rest encryption elsewhere is unchanged. |
| SI-12 | SCTM status Partially implemented to Implemented, through AI-8.15.1, AI-8.15.2, AI-8.15.3, CO-1.3.5 built on 2029-06-22. | Teodor Lindqvist | Examine | Agent memory retention (AI-8.15.1) is AI. Evidence mapping (CO-1.3.5) is examined. Its assistant is not in use. |
| SI-4(12) | SCTM status Partially implemented to Implemented, through DE-3.1.6 built on 2029-09-24. | Teodor Lindqvist | Examine | The AI triage step is AI. The automated alerting playbooks are re-run through the automation check. |
| SI-7(1) | SCTM status Partially implemented to Implemented, through AI-8.15.1, AI-8.15.2, AI-8.15.3, AI-8.4.4, DI-5.4.3 built from 2029-06-22 to 2029-12-31. | Teodor Lindqvist | Examine, Re-run checks | Agent memory integrity (AI-8.15) is AI. Endpoint integrity checks (DI-5.4.3) are examined and re-run. |

## Controls Claimed Beyond the Set

The activities built after 2029-05-31 also claim CA-8(2), IR-4(12), PM-1, PM-16, RA-10, SA-11(8), SA-11(9), SC-26, SI-7(17). These sit in the SCTM's Claimed Beyond the Set list, outside the scope the SAP records. The branch does not assess them for the ATO and names them so the AO knows they exist.

## What Keeps Its 2029 Method

Every other control in scope keeps the method the approved plan set for the 2029 window. For each one, the assessor also examines the cycle records filed between 2029-06-01 and 2029-12-31, so the SAR reads the control as it ran, not only as it was built.

## Limits and Open Terms

- The list reads the repository as it stood on 2029-12-31 on the demo clock. A change the program records after that date reaches the SAR only if the ISSM sends it before 2030-02-06.
- Six non-AI live tests need windows. If the ISSM cannot book them by 2030-01-31, the branch reports the shortfall to the AO and the ISSM under the revision's slip-reporting term, and the SAR states which determinations rest on examination alone.
- This list states methods, not results. Every determination arrives in the SAR, due 2030-02-15.
