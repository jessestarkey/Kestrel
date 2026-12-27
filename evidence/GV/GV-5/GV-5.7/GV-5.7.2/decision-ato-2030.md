# Decision ATO-2030: The Authorization to Operate KESTREL, and the Matters Before the AO on 2030-08-30

> **Notional system.** KESTREL is fictional. This record shows what a government AO's authorization decision with conditions, exclusions, and related rulings holds.

| Field | Value |
|---|---|
| Decision ID | ATO-2030 |
| Decision by | The government AO, with the AO's action officer and staff (all notional and unnamed) |
| Package | PKG-2030-01 of 2030-04-15, with the addendum of 2030-07-31 under C11 (`evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md`) |
| Decision date | 2030-08-30, on the demo clock |
| Decision | **Authorize with conditions**, for a shortened term, with named exclusions and one hold point |
| Effective | 2030-08-30. The interim authorization to test under IATT-2028-EXT2 ends on this decision |
| Authorization ends | 2031-08-31, unless the AO ends it earlier on notice under a condition below |
| Sent to | Marcus Oyelaran, ISSM, and Dana Whitfield, program manager |
| Copies | Jordan Ellery, PMO ISSE, Ruth Castellanos, chief engineer, Ingrid Solberg, ML lead, and Colette Marchetti, the SCA's lead assessor (notional) |

## 1. Summary

| No. | Matter | Ruling |
|---|---|---|
| 1 | The ATO | Authorized with conditions A1 to A20, ending 2031-08-31. Flight safety and keys tier production use waits on hold point H1 |
| 1a | Ruling 3 and the ten products with no threat model | Ruling 3 is amended. The ten stay in scope under A1, with dated gates and a hard consequence |
| 2 | The addendum under C11 | Complete with exceptions. Item 8 is not met, and item 10 must be reissued |
| 3 | C8 and the request for 2030-10-31 | Granted with conditions, folded into A1. C8 itself is recorded as not met |
| 4 | The four RHEL 9 deviations | All four accepted with conditions, with a shorter term for RHEL-09-231190 |
| 5 | GOV-2029-024 to GOV-2029-026 | Concurrence with 2030-10-31, with conditions |
| 6 | CA-8 and CA-8(1) for PT-2030-01 | Credit for the internal paths and the outbound flows. The 2030 test is not complete until PT-2030-02 tests the perimeter from an untrusted origin |
| 7 | Conditions awaiting the AO | C2, C11, C13, T5, and T6 met with notes. C8 not met. C4, C5, and C15 carried as ATO terms |
| 8 | Compliance Program Plan Sections 2 and 3 | Approved with changes, due 2030-09-30 |
| 9 | Other matters | The second inaccurate report, ACC-2029-002, the SSP, the connections, outside parties, and this office's own misses |

## 2. What the AO Read

The AO read its own decisions of 2030-05-06, 2030-05-31, 2030-06-26, and 2030-07-01, and its comments of 2030-06-26. It read `tools/authorization/iatt.yaml`, the addendum and its reissued attestation, and the July monthly summary (`evidence/RK/RK-1/RK-1.8/RK-1.8.2/summary-2030-07.md`).

It read the SSP at version 0.112, the SCTM at version 0.103, `tools/poam/poam.yaml`, `tools/risk/register.yaml`, `tools/risk/acceptances.yaml`, and `threat-models/register.yaml`. It also read the deliveries that reached it directly and are not yet in the program's records.

| Party | Delivery | Date |
|---|---|---|
| The SCA | SCA-2030-08, RAR-2029-01 Revision 1, and a re-furnished SAP-2029-01-R1 with its cover note | 2030-08-28 |
| Tern Point Security Testing (notional) | The PT-2030-01 closeout, with the return or destroy certificate | 2030-08-22 |
| The inspection team lead (notional) | The CRI-2030-014 closeout review | 2030-08-27 |
| The internal review office (notional) | IA-2030-02 report, and the August follow-up on IA-2030-01-01 | 2030-08-28 and 2030-08-27 |
| The C28 provider (notional) | The August response on the notes copy, the backup expiry, and PT-2029-01 | 2030-08-23 |
| The sensor firmware house (notional) | The response on its SPRS and CMMC status | 2030-08-28 |

The AO examined the records alone, and neither the AO nor its staff inspected a live system for this decision. Where a record is marked Notional, the AO reads it as described, as the SCA does. Where the AO checked a delivery's claim against the repository, this record says so.

## 3. The ATO Decision

### 3.1 The Decision

The government AO authorizes KESTREL to operate, with conditions A1 to A20, from 2030-08-30 to 2031-08-31. The term is one year, as the SCA recommends, and not the usual three, because of the inaccurate reports Section 11.1 sets out.

The authorization carries forward the PMO ISSE's risk acceptance delegation, with its ceiling of Very Low in the flight safety and keys tier and Low elsewhere. The basis documents are CCSD 1.2, SADD 1.0, SSP 0.112 until A13 replaces it, SCTM 0.103, Continuous Monitoring Plan 2.0, and the POA&M.

### 3.2 Why Not Deny

The record now shows operation, which the AO found missing on 2030-05-31. A hands-on test of production reported on 2030-07-19 and rates no finding Critical or High (`evidence/AP/AP-3/AP-3.5/AP-3.5.1/delivery-pt-2030-01-report.md`). The SCA's reissued RAR puts the aggregate residual risk at Moderate under stated scope limits.

C2 is met, the restore tests are re-verified, the SCTM is corrected, and the full Continuous Monitoring Plan is approved and in force. Every SCA cycle that fell due by 2030-06-30 now holds a delivered determination. A denial would stop a program whose residual risk the AO's own appetite allows it to accept.

### 3.3 Why Not a Further Interim Authorization

The SCA offers, as its alternative, a further interim authorization to test ending 2030-10-31, and the AO declines it for three reasons.

1. The AO stated on 2030-05-06 that EXT2 was the last extension it expected to grant. It would weigh another only for a shortfall from a party outside the program.
2. The shortfall that drives the alternative is the ten threat models. That shortfall is the program's own, since the funding the program reported on 2030-06-12 did not exist.
3. The term set on 2030-05-31 ends the interim authorization on a second inaccurate report, and Section 11.1 finds that one occurred. Extending an authorization that this term would end makes no sense.

### 3.4 Where the AO Relies on the SCA and Where It Differs

The AO relies on the SCA for the risk scores in RAR-2029-01 Revision 1, for the retirement of ASR-2030-02-F01 and ASR-2030-03-F01 and F02, and for the three new findings ASR-2030-04-F01 to F03. The AO also adopts the SCA's three exclusions and its conditions A-1 to A-6, renumbered below.

The AO differs from the SCA on the four points that follow.

1. **A hold point in the flight safety and keys tier.** The SCA would authorize the full scope less its exclusions. The AO holds production use that reaches fielded aircraft or live missions until four conditions are met, as Section 3.6 sets out.
2. **Item 8 of the addendum.** The SCA accepted POAM-2030-023's closure. The inspection team lead found six of the eight keys tier checklists partial, and two results asserted with no record. The AO checked `evidence/DI/DI-3/DI-3.1/DI-3.1.2/dc-vault-01-windows-server-2022-stig.cklb` itself and found ten rows, one of them "The STIG's other requirements" marked not reviewed.
3. **The second inaccurate report.** The SCA did not address the funding record of 2030-06-12. The AO finds it is the second inaccurate report under the term of 2030-05-31.
4. **Ruling 3.** The SCA left the choice to the AO. The AO amends the ruling and attaches a consequence the SCA did not propose.

### 3.5 Production Scope and Exclusions

The authorized scope is KESTREL as the SSP describes it, across the cloud, the data center, the alternate site, the pipeline, and the fleet. These components and uses are excluded from production scope until the condition named for each is met.

| No. | Excluded component or use | Until |
|---|---|---|
| E1 | Every AI use case, in operational use | It holds a Certification to Field record, under A15 |
| E2 | The mission-planning agent and the coding agent, in production | ACC-2029-001 is accepted, and for the coding agent POAM-2030-017 closes and the agent check fails a requested acceptance |
| E3 | The model withdrawal job | Its CCB-2027-209 condition closes |
| E4 | The spare aircraft, as a production asset. It stays a test asset | Its CCB-2027-209 condition closes |
| E5 | Fleet restoration | Its CCB-2027-209 condition closes |
| E6 | The onboard runtime | Its CCB-2027-209 condition closes |
| E7 | Confluence, for production content | A2 is met. It may keep its present test and engineering use |
| E8 | Flows F12 and F13 to and from the IL6 enclave through the cross domain solution | The KESTREL side of the cross domain interface is tested under A9 and the AO releases them in writing |
| E9 | Flow F7, for analyst and partner sessions | Each component the flow reaches has its live confirmations closed under A8, and partner onboarding begins |

Each component of the mission data tier also carries production traffic only after its own live confirmations close under POAM-2030-006. This repeats ruling 8 of 2030-05-31 and is condition A8.

### 3.6 Hold Point H1: Production Use in the Flight Safety and Keys Tier

Until the AO releases H1 in writing, no fielded aircraft, live mission, or release signed for a fielded system runs under this authorization. The flight safety and keys tier's components keep operating, as they did under the interim authorization, with the spare aircraft and the simulator only.

The AO sets H1 because the PMO ISSE's ceiling in this tier is Very Low, and the tier now carries Moderate risks with dates still open. These are AGG-1, TPF-2030-001 on the release path, and ASR-2030-04-F02 on the privileged session records.

Item 8 of the addendum is also unmet for exactly this tier. The AO will not let fielded operations rest on key vault and certificate authority checklists that leave most of their STIG unreviewed.

The ISSM may ask the AO to release H1 once A3, A4, A5, and A6 are met. The AO answers within ten working days of the request. A failed sample under A6 keeps H1 in place, and the AO then reads AGG-1 as High for this tier.

In practice, this authorization changes little for fielded operations before October 2030. The AO states that plainly so no team plans a fielded event before H1 is released.

### 3.7 Ruling 3 and the Ten Products With No Threat Model

Ruling 3 of 2030-05-31 excluded from production scope any POAM-2028-004 product still unmodeled on 2030-07-31. Ten products are still unmodeled, each with status pending in `threat-models/register.yaml`.

| Product | Model | Gate due under A1 |
|---|---|---|
| Jira Software and Jira Service Management | TM-012 | 2030-10-16 |
| Splunk Enterprise, Enterprise Security, and SOAR | TM-013 | 2030-10-16 |
| CyberArk Privileged Access Manager | TM-014 | 2030-10-16 |
| Keyfactor Command | TM-015 | 2030-10-16 |
| Panorama | TM-016 | 2030-10-16 |
| Pomerium Enterprise | TM-017 | 2030-10-16 |
| Ansible Automation Platform | TM-018 | 2030-10-16 |
| GitLab | TM-002 | 2030-10-31 |
| Artifactory | TM-003 | 2030-10-31 |
| Dependency-Track | TM-004 | 2030-10-31 |

The AO agrees with the SCA that excluding these ten leaves no system to authorize. They run the release path, monitoring, privileged access, certificates, and firewall management, and the controls this decision rests on run through them.

The AO therefore amends ruling 3, so the ten stay in production scope, under condition A1 and only to the dates above. The AO accepts RISK-2028-003, Moderate at 3 x 3 in the mission data tier, only until 2030-10-31.

The amendment is not a reward for the funding failure. Ruling 3 set a consequence the AO could not apply without denying the system, and the AO should have seen that on 2030-05-31. The AO replaces it with a consequence it can apply.

If no contract action or named staff funds the modeling by 2030-09-13, or any gate is not reviewed by its date, the acceptance of RISK-2028-003 lapses. The authorization then ends on the AO's notice, unless the AO decides otherwise in writing within five working days.

### 3.8 The Risk the AO Accepts

The AO accepts the aggregate residual risk of Moderate for the scope in Section 3.5, with H1 in place. Within that, the AO accepts these risks by name, each only to the date shown.

| Risk | Score | Tier | Accepted to | Basis |
|---|---|---|---|---|
| AGG-1, control effectiveness in production unproven | 2 x 5, Moderate | Flight safety and keys | 2030-12-31, and only with H1 in place until released | RAR-2029-01 Revision 1, Section 5.1 |
| TPF-2030-001, bearer cookie replay, RISK-2030-013 | 3 x 4, Moderate, as the SCA re-scores it | Flight safety and keys, for GitLab and Artifactory | 2030-09-30 | A4 |
| ASR-2030-04-F02, five closed syslog listeners | 3 x 4, Moderate | Flight safety and keys | 2030-09-30 | A5 |
| RISK-2028-003, ten products with no threat model | 3 x 3, Moderate | Mission data | 2030-10-31 | A1 |
| PT-2030-01-F01 and F02, RISK-2030-014 and RISK-2030-015 | 3 x 3, Moderate each | Mission data | 2030-12-31 | A9 |

AGG-2 and the AI risks RISK-2028-010, RISK-2029-101, and RISK-2029-102 are not accepted. Exclusions E1 and E2 avoid them instead. AGG-3 is Low at 1 x 4 and is carried on its POA&M dates. Every other open register entry is carried at its current score on its POA&M dates.

The AO does not accept any High risk in the flight safety and keys tier, and the risk appetite still forbids it. If any accepted risk above returns to High, the ISSM tells the AO within one working day.

## 4. The Package Addendum Under C11

**Ruling: complete with exceptions.** The AO decides the ATO on it rather than defer, since every exception is bounded by a dated condition and H1 covers the tier the exceptions touch.

| No. | Item | AO's ruling | Note |
|---|---|---|---|
| 1 | Hands-on penetration test report | Met | No finding rated Critical or High. Section 7 decides CA-8 |
| 2 | RAR-2029-01 reissued, AGG-1 below High | Met late, on 2030-08-28 | The lateness is the SCA's, 35 days. The program asked under C13 on time |
| 3 | The 26 flight safety and keys confirmations | Met with a note | Twenty-two rest on one table with no window record cited (SCA observation O-2). A6 samples five on the live system. The four exclusions are E3 to E6 |
| 4 | SCTM corrected | Met | `evidence/GV/GV-5/GV-5.9/GV-5.9.2/sctm-corrections-2030-06.md` |
| 5 | Restore tests re-verified | Met | ASR-2030-02-F01 retired on 2030-08-28 |
| 6 | Condition C2 | Met with a note | See Section 8 |
| 7 | ConMon Plan decision and plan in force | Met | Version 2.0, in force from 2030-07-01 |
| 8 | Current STIG checklist and credentialed ACAS result for each keys tier asset | **Not met** | See below |
| 9 | C14 re-verification | Met with a note | The SCA's observation O-1 on the date the terms reached the program stands |
| 10 | Package Accuracy Attestation reissued | Met in form, **to be reissued** | Its statement that no gap is stated as closed without a record is untrue for item 8 and for POAM-2028-005 |

**Item 8.** The addendum reads Met because every keys tier asset has its own checklist. The inspection team lead found that six of those eight checklists hold about ten rows, with the rest of the STIG marked not reviewed (`scratchpad/outside24/inspection/cri-2030-014-closeout.md`, Section 2). The AO confirmed the same pattern itself in the `dc-vault-01` checklist.

The addendum also says the APIC has a credentialed audit and that the ISSM accepted the StorageGRID alternative in writing. Neither the scan result nor the signed acceptance is in the repository. Three Tier 0 workstations, `kpaw-dc-01`, `kpaw-dc-02`, and `kpaw-alt-01`, are built and appear in neither the export nor the filing.

A partial checklist is not a current checklist, so the item is not met. POAM-2030-023 closed before the evidence for it held, and A3 sets the remedy.

**POAM-2028-005.** The addendum told the AO the item closed on 2030-07-31. The SCA finds the closure unsupported, since the threat model register and the model's risk tracking do not show the re-run, and no Confluence file log source exists (ASR-2030-04-F01). The AO checked `threat-models/register.yaml` and found TM-001's last review dated 2030-07-01, stating that the re-run is still that item's own work.

**This office's own miss.** The AO's staff owed the ISSM an answer on completeness within five working days of 2030-07-31, by 2030-08-07. No answer was sent to the ISSM by that date. This is the second miss of that term, and the AO said on 2030-05-06 it would report a second miss in writing. This record is that written report to the ISSM.

## 5. C8 and the Request for 2030-10-31

**C8 is not met.** POAM-2028-004 did not close by 2030-07-31, and POAM-2028-005's closure does not hold. The slip report of 2030-07-03 reached the AO before the milestone's date, so the AO records no second reporting breach under C8.

**The request is granted with conditions.** POAM-2028-004 may carry the gate dates in Section 3.7, ending 2030-10-31, on four conditions, which A1 records.

1. Dana Whitfield sends the AO, by 2030-09-13, the executed contract action that funds the 240 modeling hours, or the named people who will do the work with their hours and the work they drop.
2. Each gate is reviewed by Jordan Ellery, PMO ISSE, by its date, with the model, its snapshot, and its decision filed in `threat-models/register.yaml`.
3. Any slip of a gate goes to the AO in writing before its date. No gate date moves without the AO's own written decision.
4. No further date will be granted for any gate, and Section 3.7 states what follows a miss.

The AO notes that the program asked the contracting officer for award by 2030-08-30. The records hold no award by this decision's date, so the first condition is a real test.

**POAM-2028-005 is reopened.** The Platform Team reopens it by 2030-09-06 and answers ASR-2030-04-F01 by 2030-09-30, as A2 states. Any of its eleven findings still open on that date goes to the Risk Acceptance Process as its own entry, as ruling 3 allowed.

**This office's own delay.** The request of 2030-07-03 waited 58 days for this answer. The AO should have answered it within the 15 working days it promised for acceptances, and it did not.

## 6. The Four RHEL 9 Deviations

The ISSM sent four CAT I deviations on 2030-07-28 under POAM-2030-035 and POAM-2030-036 (`evidence/DI/DI-3/DI-3.1/DI-3.1.2/ao-deviation-requests-2030-07.md`). A board deviation is not the AO's risk acceptance, and the program was right to send them.

| Rule | Item | Ruling | Expires | Terms |
|---|---|---|---|---|
| RHEL-09-215105 | POAM-2030-036 | Accepted | 2031-08-31 | The FIPS:KESTREL-CNSA policy is the FIPS policy narrowed to CNSA suites, which is stricter than the rule. The baseline role must verify it on every run |
| RHEL-09-255065 | POAM-2030-036 | Accepted | 2031-08-31 | The narrowed SSH cipher list is a subset of the rule's list. The role verifies it on every host |
| RHEL-09-255075 | POAM-2030-036 | Accepted | 2031-08-31 | The narrowed SSH MAC list is a subset of the rule's list. The role verifies it on every host |
| RHEL-09-231190 | POAM-2030-035 | Accepted with a shorter term | 2031-02-28 | The host LUKS2 volume protects guest data only while it stays on that volume. The terms below apply |

For RHEL-09-231190, the AO adds three terms to its acceptance. First, the ISSM shows by 2030-10-31 that every copy of a guest image or volume outside its host, including backups, is encrypted. Second, any RHEL 9 guest in the flight safety and keys tier, including the key import hosts, encrypts its own partitions as the rule states by 2030-12-31. Third, if the first term is not shown, the rule applies as written to every guest.

The repository holds no entry for any of the four in `tools/risk/acceptances.yaml`, and the ISSM's score is not filed. The ISSM enters each acceptance with its score and expiry, and records it against each rule in every RHEL 9 checklist, by 2030-09-30 under A16.

SC-8(1) and SC-13 still rest on POAM-2030-036 until that entry and the checklist records exist, as the SCA noted.

## 7. CA-8 and CA-8(1) Credit for PT-2030-01

**CA-8(1): credited.** Tern Point worked under the SCA's subcontract IAB-ST-2030-04, outside the program, as ruling 4 already found.

**CA-8: credited in part for 2030.** The AO, with the SCA, credits PT-2030-01 for the internal paths TP-01 to TP-08 and for the outbound flows F29 and F30. Those paths were tried against the running system, which ruling 4 required.

The AO does not credit the external perimeter block as a test from an untrusted origin. Tern Point's source block sat inside the performer's trusted egress range (observation O-01, report Section 8). The test also never reached the KESTREL side of the cross domain interface, since the rules set no path to it (Tern Point closeout, Section 1.3).

The 2030 test under CA-8 is complete only when PT-2030-02 runs the perimeter block from outside every trusted range and tests the KESTREL side of the cross domain interface. That test must report to the AO by 2030-12-31 under A9.

PT-2030-02 is registered as an outside-only test, yet most of the findings it must retest need inside paths (Tern Point closeout, Section 5). The ISSM adds those paths and test accounts to its rules, with the SCA, before they go out under A9.

## 8. The Conditions Awaiting the AO

| Condition | Ruling | Note |
|---|---|---|
| C2 | Met with a note | Both state backends replicate to US Gov Arizona, and mt1-devtest was rebuilt there on 2030-07-23. The rebuild read the hub's outputs from the copied state and built no hub (SCA observation O-7). POAM-2028-002 milestone 3 still reads done with no record (ASR-2030-04-F03). A11 covers both |
| C8 | Not met | Section 5 |
| C11 | Met, complete with exceptions | Section 4. Item 8 and the attestation are carried as A3 and A12 |
| C13 | Met | The request of 2030-07-17 named the cause and the party. The AO never answered it. The RAR arrived on 2030-08-28, which closes the question |
| T5 | Met with a note | The SCA concurred in writing with all five changes on 2030-08-28, effective from 2030-06-27. The concurrence came eight weeks late, after three requests. The program asked on time and told the AO on 2030-07-03. The AO never gave the direction asked for, and it is now moot |
| T6 | Met with a note | The ISSM's list of 2030-07-19 named ten untested far sides, and missed F7, F12, F13, F17, and F37. Tern Point's closeout of 2030-08-22 gives the full fourteen. The certificate arrived on 2030-08-22, four days late, by Tern Point's own error. The ISSM files both by 2030-09-06 |
| C4 | Carried as A8 | The August summary reports the standing, and A8 carries the mission data tier |
| C5 | Carried as A15 | The August summary is due 2030-08-31 |
| C15 | Carried as A14 | Every item whose date the AO set stays watched |
| POAM-2030-018 | The move to 2030-09-15 is accepted | Reported to the AO on 2030-07-29, before its date. The internal review office moved IA-2030-01-01 from High to Low on 2030-08-27, and the AO notes that change |

## 9. Compliance Program Plan Sections 2 and 3

The PMO ISSE sent Sections 2 and 3 of version 0.2.2 on 2030-08-14 (`evidence/GV/GV-2/GV-2.1/GV-2.1.4/compliance-program-plan-approvals-2030-08.md`). The AO read both against SAP-2029-01-R1 as re-furnished, the Continuous Monitoring Plan 2.0, and the past year's assessment practice.

**Ruling: approved with changes, effective 2030-08-30.** Where the present text and a change below differ before the change lands, the change governs.

| No. | Section | Change |
|---|---|---|
| CP-1 | 2, Completion | State that the SCA reports its own slip of any delivery to the AO in writing before the delivery's date, as SAP-2029-01-R1 Section 9 requires. The SCA missed four such reports in July and August |
| CP-2 | 2, Accepting an external assessment | Name the record where the AO's acceptance of each provider's assessment is filed, and state that the acceptance lapses when the provider's authorization lapses |
| CP-3 | 3, Methods | State that any determination resting on examination of records alone says so in the report. Each year, the quarterly-keys and quarterly-privileged tiers include samples taken on the live system |
| CP-4 | 3, Penetration testing | Replace "the annual test by the independent provider" with the route actually used, and the AO's decision on credit. Require the perimeter block from outside every trusted range, the KESTREL side of each interconnection, and inside paths for any retest |
| CP-5 | 3, AI red teaming | State that no Certification to Field rests on a red team engagement that has not reported, and name the provider route for RT-2029-01 once A18 settles it |

The front matter's phasing note still dates the first post-ATO cycle from 2029-06-30. It is outside these two sections, but the PMO ISSE corrects it in the same version.

The changes land by 2030-09-30 in a new plan version whose history row cites this decision. If they do not land, the approval of both sections lapses on 2030-10-01 and they return to Pending.

## 10. The Steering Committee's Request on GOV-2029-024 to GOV-2029-026

**Ruling: concurrence with 2030-10-31, with conditions.** Each item holds an AI board condition that gates partner release or fielding, which E1 and E2 exclude. The new date therefore moves no AI risk into operational use.

The AO credits the committee's chair for withdrawing the SC-2030-06 re-dating on 2030-07-28. These conditions were first due on 2029-03-31 and have moved four times, so the AO attaches three conditions.

1. Ingrid Solberg sends the committee, by 2030-09-30, a dated plan for each condition, with its owner and each step.
2. Each hold stays in place, and no Certification to Field record for these use cases is signed while a condition is open.
3. No further move of these dates is granted. A condition still open on 2030-10-31 goes to the AO in writing before that date, with the use case's certification held.

## 11. Other Matters the AO Must Answer

### 11.1 The Second Inaccurate Report

On 2030-06-26 the AO said it would weigh the funding record of 2030-06-12 under the term for a second inaccurate report, if the stated funding did not exist. The correction of 2030-07-03 states plainly that it did not exist (`evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funding-record-correction.md`).

The AO therefore finds that the funding record was the second inaccurate report to the AO. The first was the C8 report of 2030-03-26, withdrawn on 2030-05-31. The term permitted the AO to end the interim authorization on notice.

The AO also finds item 8 of the addendum inaccurate as sent, for the reasons in Section 4. The POAM-2028-005 closure is unsupported, as the SCA finds, and the AO does not count it as a further false report.

The AO does not issue notice ending the interim authorization, since this decision ends it. The AO credits the program for stating the funding error plainly when asked, and for the C18 notice that every lead acknowledged.

These findings weigh in the ATO decision itself instead. They are the reason for the one-year term, for hold point H1, and for standing term A14. Under A14, a further inaccurate report to the AO is grounds to end this authorization on notice.

### 11.2 ACC-2029-002, the Coding Agent

ACC-2029-002 expires at the ATO decision or on 2030-12-18, whichever comes first, so it would expire today. The AO extends it to 2030-12-18 on the same terms, for development and test use only, with the production workload at zero replicas. ACC-2029-001 stays refused, and ACC-2028-006 stands to 2030-12-18 as granted on 2030-05-31.

### 11.3 The SSP

SSP 0.112 is dated 2030-05-31, and its Section 1 still says that KESTREL is not yet built and that every outcome is planned, and its board snapshot is dated 2026-12-22. An authorized system needs an SSP that describes it as built. A13 requires SSP version 1.0, carrying this decision's scope, exclusions, connections, and conditions, by 2030-09-30.

### 11.4 The Connections

The interim authorization's connections named F11, F14, F15, F28 to F31, F38, F40, and F44, and excluded F7, F13, and F17. The access point register marks F12 and F37 as crossing the boundary as well (`infra/network/access-point.yaml`), and the authorization named neither.

Vendor support sessions over F37 have run during the test, as the vendor access reviews show. The AO adds F37 to the connections and ratifies its earlier use, on the ISSM's filing of its interconnection record and its use since 2028 by 2030-09-30. F12 joins F13 under exclusion E8 until the cross domain interface is tested.

### 11.5 Outside Parties

**The C28 provider.** PT-2029-01 never ran and no report exists, which confirms the program's correction of 2030-06-26. The provider cannot destroy its copy of the EMU-2030-01 log and notes until the program confirms receipt. The ISSM confirms receipt, or states what is unreadable, by 2030-09-06.

The AI red team RT-2029-01 still sits under C28 (SCA observation O-8). No AI use case may rely on it for Certification to Field. Ingrid Solberg and the ISSM name a provider route for RT-2029-01 by 2030-10-31 under A18.

**The sensor firmware house.** Its CMMC Level 2 certificate ends on 2030-08-30 with no new status, and it still holds KESTREL CUI, the sensor interface control documents. The AO accepts its plan of read-only copies, no new CUI, and return or destruction if no status posts by 2030-09-25.

The ISSM confirms the read-only state in writing through Payload Vendor B by 2030-09-04. The ISSM files the C3PAO result, or the destruction certificate, by 2030-09-30. Payload Vendor B shares no new KESTREL CUI with the firmware house until a status posts.

**Tern Point.** The AO accepts the return or destroy certificate of 2030-08-22 as meeting change 4. Tern Point holds nothing from PT-2030-01, so PT-2030-02 needs the report furnished again under its own rules.

### 11.6 The Internal Review Office

IA-2030-02 raises no High finding, so none came to the AO under the audit charter. The AO notes IA-2030-02-03, which finds that hardening and STIG departures follow a board path that bypasses the acceptance ladder the AO approved.

A board deviation of a CAT I rule is not the AO's acceptance, as Section 6 found. Under A19, the ISSM sends the AO every board deviation of a CAT I rule in force by 2030-10-31, and the program settles one approval path by 2030-11-30.

### 11.7 The SCA's Own Misses

The SCA reported four misses of its own in SCA-2030-08, Section 11. The AO accepts that report and records each miss against the SCA. The AO notes that the SCA's August determinations rest on records alone, with no live system examined and no person interviewed. Condition A6 and change CP-3 in Section 9 answer that limit.

### 11.8 This Office's Own Misses

The AO's staff did not answer on completeness by 2030-08-07. The AO did not answer the C8 request of 2030-07-03, the T5 question of 2030-07-03, the C13 request of 2030-07-17, or the T6 question of 2030-08-18. The steering request and the four deviations waited more than a month.

The AO decided the ATO on its committed date, and every matter above is answered today. Under this authorization, the AO answers any request for a decision within 15 working days, and tells the ISSM in writing on that day if it cannot.

## 12. Conditions of the Authorization

| ID | Condition | Owner | Due |
|---|---|---|---|
| A1 | Fund the ten models by contract action or named staff, and review each gate by its date in Section 3.7. A miss ends the acceptance of RISK-2028-003, and the authorization ends on the AO's notice | Dana Whitfield, program manager, for funding. Security Team for POAM-2028-004. Jordan Ellery, PMO ISSE, for the gates | 2030-09-13 for funding, 2030-10-16 and 2030-10-31 for the gates |
| A2 | Reopen POAM-2028-005, and answer ASR-2030-04-F01 with the TM-001 re-run, the Confluence file log source as code with a dated sample, and verification by an ISSO outside the work. Confluence stays under E7 until then | Owen Pritchard, Platform Team lead, with Jordan Ellery, PMO ISSE | 2030-09-06 to reopen, 2030-09-30 to answer |
| A3 | Meet item 8 and CRI-2030-014-F02 on the inspection team lead's five steps. Reopen POAM-2030-023 or open a successor | Marcus Oyelaran, ISSM, with the Platform Team | 2030-09-06 to reopen, 2030-09-30 for the evidence |
| A4 | Put a measure in place that stops the TPF-2030-001 replay from outside the performer's confirmed range, then fix it for GitLab, Artifactory, and Pomerium, with a retried replay that fails | Owen Pritchard, Platform Team lead | 2030-09-13 for the measure, 2030-09-30 for the fix |
| A5 | Answer ASR-2030-04-F02 and R1-3 from Splunk's own index history, and re-run each detection that reads the five sources. If the CyberArk vault records never reached Splunk, tell the AO within one working day | Marcus Oyelaran, ISSM, with the Logging Administrators | 2030-09-30 |
| A6 | Sample five of the 22 key tier confirmations on the live system under R1-1. A failed sample keeps H1 in place | Colette Marchetti, the SCA's lead assessor (notional), with Imogen Thrale (notional) | 2030-09-26 |
| A7 | Hold point H1 stays in place until the AO releases it in writing, on the ISSM's request once A3 to A6 are met | The government AO, on Marcus Oyelaran's request | Within ten working days of the request |
| A8 | Close the mission data tier's live confirmations under POAM-2030-006. Each component carries production traffic only once its own confirmations close | Ruth Castellanos, chief engineer, with the Security Team | 2030-12-18 |
| A9 | Send the AO the PT-2030-02 rules, with inside retest paths, a perimeter block outside every trusted range, and the KESTREL side of the cross domain interface. Fix PT-2030-01-F01 and F02, and report the retests | Marcus Oyelaran, ISSM, with the SCA, for the rules and report. Owen Pritchard for the fixes | 2030-11-13 for the rules, 2030-12-31 for the report |
| A10 | Cover the session replay and share mount techniques under R1-4, shown by a replay that raises an alert | The Security Team | 2030-10-31 |
| A11 | Correct POAM-2028-002 milestone 3 under ASR-2030-04-F03. In the November exercise, show a spoke running with US Gov Virginia unreachable | Platform Team, with Marcus Oyelaran, ISSM | 2030-09-30 for the correction, 2030-11-30 for the exercise |
| A12 | Reissue the Package Accuracy Attestation with item 8 and POAM-2028-005 stated as they stand | Jordan Ellery, PMO ISSE, countersigned by Dana Whitfield | 2030-09-15 |
| A13 | Issue SSP version 1.0 for the authorized system, with this decision's scope, exclusions, connections, and conditions | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-09-30 |
| A14 | Standing term. Every statement to the AO that an item is met or closed cites a dated verification by a person outside the work, and the cited record is read before sending. Report any slip of an AO-set date before the date. A further inaccurate report is grounds to end this authorization on notice | Marcus Oyelaran, ISSM | Standing to 2031-08-31 |
| A15 | Standing terms R-4 and R-6. No AI use case in operational use without Certification to Field, and no agent beyond its acceptance. File each monthly summary by the month's last day, with any correction filed beside it | Ingrid Solberg, ML lead, for R-4. Marcus Oyelaran, ISSM, for R-6 | Standing to 2031-08-31 |
| A16 | Enter the four RHEL 9 acceptances with the ISSM's scores, record them in each checklist, and meet the RHEL-09-231190 terms | Owen Pritchard, Platform Team lead, with Marcus Oyelaran, ISSM | 2030-09-30 for the entries, 2030-10-31 and 2030-12-31 for the terms |
| A17 | File the F37 interconnection record and its use since 2028. File Tern Point's certificate and its full list of fourteen flows | Marcus Oyelaran, ISSM | 2030-09-06 for the Tern Point records, 2030-09-30 for F37 |
| A18 | Confirm receipt of the C28 copy. Confirm the firmware house's read-only state, then file its C3PAO result or destruction certificate. Name a provider route for RT-2029-01 | Marcus Oyelaran, ISSM, with the supply chain lead. Ingrid Solberg for RT-2029-01 | 2030-09-06, 2030-09-04 and 2030-09-30, and 2030-10-31 |
| A19 | Send the AO every board deviation of a CAT I rule in force, with the ISSM's score, and settle one approval path for tool register exceptions under IA-2030-02-03 | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-10-31 for the deviations, 2030-11-30 for the path |
| A20 | Re-score RISK-2030-011 to 2 x 5 and RISK-2030-001 on the RAR's reading. Send the reauthorization package with the year-2-2030 SCA report | Jordan Ellery, PMO ISSE, with each risk owner, for the register. Marcus Oyelaran, ISSM, for the package | 2030-09-15 for the register, 2031-07-15 for the package |

The AO decides reauthorization by 2031-08-29 on a package received by 2031-07-15. The SCA's year-2-2030 cycle reports by 2031-06-30, so the package can carry it.

## 13. What This Decision Does Not Decide

This decision certifies no AI use case and accepts no agent for production. It does not retire any SCA, inspection, or internal audit finding, since each belongs to the party that raised it. It does not close any POA&M item, and the program enters each ruling in its own records.

Issued by the government AO on 2030-08-30, on the demo clock.
