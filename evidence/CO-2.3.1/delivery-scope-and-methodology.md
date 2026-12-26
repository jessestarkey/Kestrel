# Delivery: Scope and Methodology for KESTREL's First Annual Security Review, ASR-2030-01

> **Notional system.** KESTREL is fictional. This record shows what the SCA's scope and methodology for the first annual security review holds.

| Field | Value |
|---|---|
| Party | Colette Marchetti, lead assessor of the Independent Assessment Branch (notional), the SCA, on behalf of the government AO |
| Delivered | Scope and methodology for annual security review ASR-2030-01, with rules of engagement ROE-ASR-2030-01 for the penetration test (notional, filed in eMASS) |
| Delivery date | 2030-03-02 |
| Received by | Marcus Oyelaran, ISSM |
| Governing plan | SAP-2029-01-R1, approved by the government AO on 2029-12-23 (`evidence/RK-1.5.3/decision-sap-2029-01-r1.md`) |
| Unblocks | CO-2.3.1, and the fieldwork of CO-2.3.2 |
| Approval steps this scope needs | (1) The ISSM's concurrence on scope, access, and evidence, (2) the PMO ISSE's confirmation of the control list against the SCTM, and (3) the ISSM's approval of ROE-ASR-2030-01 |

## 1. Purpose and Basis

This delivery fixes what the first annual security review covers and how the branch reaches each determination. The SIP gives the review to the SCA, with the ISSM for access and evidence (`docs/04-sip/13-compliance.md`, CO-2.3). The SADD asks the review to confirm that earlier fixes still hold and to state any surface it cannot assess (`docs/03-sadd/13-compliance.md`, CO-2.3.1).

The review runs under the procedures of SAP-2029-01-R1, which govern every cycle opening before 2030-12-23. No plan revision trigger applies, because the scope below is a subset of the SCTM scope recorded in `tools/compliance/sap-scope.yaml`. The branch therefore informs the government AO of this scope rather than asking for a new plan approval.

This review is separate from two other pieces of SCA work. First, the ATO assessment's SAR and RAR are another team's deliveries, and this scope does not restate or replace them. Second, the calendar's year 1 family cycles, year-1-2029 and year-1-sc-2029, keep their own records under CO-2.2 (`tools/compliance/assessments.yaml`). Where a control sits in both, this review's determination is shared with that cycle rather than repeated.

## 2. The Approval Steps

The scope takes effect through three steps, and fieldwork opens only after all three.

1. **ISSM concurrence.** The SIP makes the ISSM responsible for access and evidence. The branch asks the ISSM to concur with the scope, the evidence requests in Section 6, and the access in Section 7 by 2030-03-16.
2. **PMO ISSE confirmation.** The PMO ISSE confirms each control below against SCTM 0.101, following the scope review pattern of RK-1.5.2. The PMO ISSE may correct a control's designation but may not remove a control from the scope.
3. **Rules of engagement.** The penetration testing record has the ISSM approve every engagement's rules (`tools/pentest/pentest.yaml`). The branch asks the ISSM to approve ROE-ASR-2030-01 in Section 8 by 2030-03-31, after which Tern Point signs it.

The lead assessor sends this scope to the government AO on the delivery date. Any change after concurrence is sent again to the ISSM and the AO before it applies.

## 3. How the Branch Chose the Scope

The first year's scope has six parts. Assessing all 368 implemented controls again would repeat the ATO assessment and would add little, since the ATO fieldwork ended on 2029-05-31. The branch instead chose the controls where a determination is most likely to have changed.

1. **Volatile controls.** These are the 20 controls in the ConMon's three quarterly tiers, because they change with every release or decay fast (`tools/github/wiki/Continuous-Monitoring-Plan.md`, Section 2). The change tier has only the ISSOs' self-assessment until the year 2 family cycle, so this review gives it its first independent pass. AC-6 joins this group because the production agent identities added since the ATO fieldwork change its scope.
2. **Controls changed since the ATO fieldwork.** The branch read every evidence record dated after 2029-05-31 and kept each control in the SCTM set that such a record supports. That gives 16 controls.
3. **Penetration testing controls.** CA-8 and CA-8(1) are in scope because the ATO assessment never received a penetration test result.
4. **Earlier fixes.** These are the controls of the six POA&M items completed since 2028, to confirm each fix still holds, plus IA-3 for open item POAM-2029-001.
5. **A rotating share.** The year 3 families, CP, IR, AT, PL, PM, and CA, wait longest for their next independent pass, in the cycle year starting 2031-07-01. The branch samples five of their controls now.
6. **Controls with no evidence.** The ISSOs' completeness review of 2029-05-30 found four implemented controls with no evidence record (`evidence/CO-1.3.3/2029-Q3.md`). They are in scope to learn whether the gap has closed.

### 3.1 The Controls in Scope

| Part | Controls | Count |
|---|---|---|
| 1. Volatile | SC-8, SC-8(1), SC-12, SC-12(1), SC-13, SC-17, SC-23, AC-6, AC-6(1), AC-6(2), AC-6(5), AC-6(9), AC-6(10), IA-2(1), CM-2, CM-3, CM-3(2), CM-6, CM-7, SI-2, SI-2(2) | 21 |
| 2. Changed since 2029-05-31 | AC-3, AU-6(1), AU-12, CA-5, CA-7, IR-4, IR-4(1), PL-2, RA-3, RA-5, RA-7, SA-11, SA-15, SI-4(2), SI-7(1), SI-12 | 16 |
| 3. Penetration testing | CA-8, CA-8(1) | 2 |
| 4. Earlier fixes | SC-7, AC-17, CP-7, CP-10, SA-22, CM-12(1), IA-3. SC-13, SI-2, RA-3, and SA-11 are also earlier-fix controls, already counted above | 7 |
| 5. Rotating share | CP-4, CP-9, IR-3, IR-6, AT-2(2) | 5 |
| 6. No evidence | AC-17(4), AC-18(1), IA-8, IA-8(1) | 4 |
| **Total** | | **55** |

### 3.2 What the Review Leaves Out, and Why

The SADD asks for every omission to be stated, since an unstated omission reads as coverage. The review leaves out the following.

- **CA-2(2).** The annual review is the outcome that holds CA-2(2), so the branch would be assessing its own activity. The year 3 family cycle assesses it instead.
- **Inherited controls.** The 49 inherited controls stay with each provider's authorization package, under Inherited Control Validation.
- **Controls claimed outside the set.** Records after 2029-05-31 also support CA-8(2), IR-4(12), PM-16, RA-10, SA-11(8), SA-11(9), SC-26, and SI-7(17). The SCTM places them outside KESTREL's control set, so no determination is made.
- **Live aircraft and stations controlling one.** The fleet is reached only through a spare ground control station, a spare aircraft's datalink equipment on the bench, and the simulator.
- **AI models and agents in production.** SAP-2029-01-R1 allows examination of the production agent identities but no testing there. AI testing stays in ML Dev/Test.
- **The operating sites' device authentication.** The SCTM places IA-3 at the operating sites in Phase 3. The review assesses IA-3 in the data center and the alternate site only.
- **The remaining year 1 family controls.** They are assessed in the year-1-2029 and year-1-sc-2029 cycles.

## 4. Methods and Determinations

Each control is determined by examine, interview, and test, as NIST SP 800-53A Rev 5 sets out, under the procedures SAP-2029-01-R1 approved. The table gives the method mix for each part.

| Part | Examine | Interview, planned but see Section 9 | Test |
|---|---|---|---|
| 1. Volatile | Evidence records, configuration in `infra/`, and the 2029 cycle records | The owning team lead for each tier | The repository's own checks run against the committed configuration, and the penetration test |
| 2. Changed | The new or revised evidence records and their source files | The performer named in each record | The repository's checks for the changed component |
| 3. Penetration testing | `tools/pentest/`, the ASP Section 7, and the AP-3.5 records | The ISSM | None, since the control is the program's own testing |
| 4. Earlier fixes | The POA&M closure record and its evidence | The ISSO who verified closure | The original check or test, repeated where the repository holds it |
| 5. Rotating share | The 2029 cycle records | The owning team | Restore and exercise results, examined rather than repeated |
| 6. No evidence | The owning outcome's activity records | The owning team | None |

A determination is Satisfied when the evidence shows the control is implemented correctly, operating as intended, and producing the intended outcome. Otherwise it is Other Than Satisfied, and the record names the specific weakness and its evidence path. The branch records a determination for every control in scope, including satisfied ones, so the record shows coverage.

**Consistency across enclaves.** The SADD asks for a comparison across enclaves rather than an isolated look at each one. For session authenticity, privileged access, TLS, device authentication, and backup recovery, the branch compares the cloud, the data center, and the alternate site, and reports any difference it finds.

**Severity and scoring.** Each finding carries a severity on the scale the POA&M uses, namely Critical, High, Medium, or Low. It also carries the branch's suggested likelihood and impact on the risk charter's 1 to 5 scale, which the ISSM rescores under the charter before entering it.

## 5. Specialized Forms of Assessment

The SADD asks the review to choose specialized forms against the program's actual threat picture rather than including all of them. The branch includes three forms and leaves out two.

1. **Penetration testing**, subcontracted to Tern Point Security Testing (notional), under the rules in Section 8. It is included because no penetration test has yet produced a result against KESTREL (`tools/pentest/pentest.yaml`).
2. **Malicious user testing.** Tern Point uses a consenting performer developer's test account as the insider starting point. It tries to reach another team's data and to misuse the developer's own tools, which tests AC-3 and AC-6 from inside.
3. **Vulnerability scanning review.** The branch does not run its own scanner. It examines ACAS, container, and dependency results the ISSM hands over, because ConMon Section 4 asks the SCA to test what monitoring does not already show.

The branch leaves out adversary emulation, since the program's own campaign EMU-2030-01 is scheduled for 2030-05-04 to 2030-05-22 (`tools/pentest/emulation.yaml`). It also leaves out AI red teaming, which the program holds under contract C28 (`tools/pentest/red-team.yaml`).

## 6. Evidence Requested from the ISSM

The branch asks the ISSM for the following by 2030-03-27, so examination can open on 2030-04-01.

- The 2030-Q1 records filed after 2029-12-31 for every control in Section 3.1, including the POA&M milestone reviews of January to March 2030.
- The compliance status store's raw output for one week in March 2030, for CM-6 and RA-5.
- The provider's account under contract C28 of whether PT-2029-01 ran.
- The current state of ACC-2029-001, ACC-2029-002, and ACC-2029-004, and of the full Continuous Monitoring Plan's approval.
- The production deployment state of the coding agent and the mission-planning agent, for AC-6.

## 7. Schedule, Team, and Access

| Item | Date |
|---|---|
| ISSM concurrence requested | By 2030-03-16 |
| ROE-ASR-2030-01 approval requested | By 2030-03-31 |
| Evidence requested | By 2030-03-27 |
| Fieldwork, examine and interview | 2030-04-01 to 2030-05-15 |
| Penetration test window | 2030-04-13 to 2030-04-30 |
| Tern Point summary due to the lead assessor | 2030-05-08 |
| Annual review report | On or before 2030-05-31 |

| Name | Role |
|---|---|
| Colette Marchetti (notional) | Lead assessor, owning the scope, every determination, and the report |
| Anselm Varga (notional) | Cloud and identity assessor, for the identity, cloud, and agent identity controls |
| Imogen Thrale (notional) | Data center and fleet assessor, for the key, data center, alternate site, and fleet controls |
| Teodor Lindqvist (notional) | AI assessor, for SA-11, SI-7(1), and the AI parts of AC-3 and SI-12 |
| Halvard Okafor (notional) | Tern Point's test lead, reporting to the lead assessor |

Every branch member reports through the SCA to the government AO, with no line to the program manager. Each needs read access to the evidence repository, eMASS, and the board, which the ISSM arranges. The testers need the access set out in Section 8.

The fieldwork window shares April with the quarterly-keys-2030-Q2 and quarterly-privileged-2030-Q2 cycles. Imogen Thrale and Anselm Varga run those cycles from the same examination, so the program answers one evidence request for both.

## 8. Rules of Engagement ROE-ASR-2030-01, Tern Point Security Testing

Tern Point Security Testing (notional) tests under the branch's own subcontract, IAB-ST-2030-04 (notional). The rules below hold every term the program's penetration testing record requires of an engagement (`tools/pentest/pentest.yaml`, `rules_of_engagement`). They add the terms SAP-2029-01-R1 set for this year.

**Independence.** Tern Point designs, builds, and operates no part of KESTREL. It holds no contract with the performer or with the C28 provider. Its test lead reports to the lead assessor, and the ISSM approves the rules, so the PMO ISSE does not scope a test of the PMO ISSE's own design.

**Window.** Testing runs from 2030-04-13 to 2030-04-30, on weekdays from 0700 to 1900 Eastern. The window ends before EMU-2030-01 opens on 2030-05-04, so the CSSP is never watching two outside tests at once.

**Targets.** The rules cover every area of the program's full test scope.

| Area | Targets |
|---|---|
| Outside paths | The access point, the Application Gateway and API Management edge, the public zone, and the CSSP and partner interconnections |
| Cloud | Every spoke, the hub, the Azure control plane, and the AKS clusters |
| Data center | The ACI fabric, the KVM hosts, the data lake, and the management segments |
| Identity | Active Directory, Entra ID, AD FS, the issuing authorities, and CyberArk |
| Pipeline | GitLab, the runners, Artifactory, and the release signing path |
| Fleet | A spare ground control station and the simulator, with a spare aircraft's datalink equipment on the bench |

**Required tests.** The rules require four things the program's record requires of every engagement.

1. Production is tested, not only Dev/Test.
2. Testers may harvest and reuse credentials and tokens they reach, and pursue escalation toward Tier 0.
3. The key integrations are in scope, namely the interconnections, the cross domain transfer paths, the Entra ID and Active Directory trust, and the CI/CD pipeline.
4. Testers retry the vendor split and the Dev/Test to production deny that the segmentation probe checks.

**Permitted techniques.** Network and service discovery, vulnerability exploitation, web and API attacks, credential attacks and reuse, privilege escalation, lateral movement, phishing of consenting test accounts, cloud control plane abuse, and container escape.

**Forbidden techniques.** Denial of service, destruction or alteration of mission data, testing of a live aircraft or a station controlling one, social engineering of staff who have not consented, and persistence beyond the window. Testers also do not test AI models or agents in production, and they do not touch a deception asset outside a window the ISSM booked with the Security Team.

**Insider starting point.** The ISSM provides one consenting performer developer test account with that role's normal grants, for the malicious user test in Section 5.

**Stop conditions.** A tester stops and calls the ISSM on reaching mission data in the clear, on any sign of a real intruder, or on any effect on mission operations. The tester then tells the lead assessor the same hour.

**Contacts.** The ISSM and the CSSP watch officer, as the program's record names, plus the lead assessor. The ISSM tells the CSSP of the window at least five days ahead, by 2030-04-08.

**Testers.** Tern Point names three testers. Each holds a CAC under Tern Point's sponsorship, is enrolled as an outside defender under AMP Section 1, signs the rules of behavior, and holds the penetration-tester entitlement only for the window.

**Data.** Findings and evidence are CUI. They stay on Tern Point's CMMC Level 2 system and go only to the lead assessor. They are returned or destroyed within 30 days after the report, and Tern Point certifies which in writing.

**Reporting.** Tern Point delivers its summary to the lead assessor by 2030-05-08. Each finding states the technique step by step, the target, and the four VPMP inputs the program's tracking uses, so the ISSM can tier it.

**Retest.** A finding the program fixes is retested by the tester who found it, as AP-3.5.3 requires. Retest is outside this window and is scheduled through the ISSM.

## 9. Limits of This Exercise

This is a notional exercise, and the branch states its limits here so no reader takes them for coverage. The branch judges every control from the KESTREL repository, whose records run through 2029-12-31 on the demo clock. No live system is examined, no person is interviewed, and Tern Point's test is a reading of the configuration a tester would meet, not a live attack.

The branch therefore treats an artifact an evidence record marks Notional as present, as the record describes it. The absence of a live tool export is never counted as a weakness by itself. However, a record that contradicts another record, a missed date, or a gap the program's own records admit does count, and the report says which kind each finding is.
