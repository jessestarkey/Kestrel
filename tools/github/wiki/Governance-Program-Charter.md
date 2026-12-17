> **Notional system.** KESTREL is fictional. This page stands in for a governing document in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Governance Program Charter.

# KESTREL Governance Program Charter

This charter sets out how KESTREL is governed. It covers KESTREL's policies, its security roles, and the two bodies that decide. It also covers exceptions, the zero trust roadmap, and the rules every user signs. It carries out the design decisions in the [Governance section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md). The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/11-governance.md) is the record of each product selection.

**NIST Control Mapping:** None for the charter as a whole. It bundles several Governance outcomes for the leaders who read them, and each section carries its own mapping.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Charter Version | 0.6 |
| Date | 2028-07-18 |
| Prepared By | PMO ISSE, with the ISSM, the program manager, and the chief engineer |
| Approved By | Each section's own authority, as listed under Approval |
| Source SADD Version | 0.5 |
| Source SIP Version | 0.3 |
| Classification / Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | PMO ISSE | Initial draft |
| 0.2 | 2027-08-04 | PMO ISSE | Recorded the approval of Sections 2 and 4. Section 4 is approved by the program manager until the steering committee first meets, since the board had to be chartered before its first decision. |
| 0.3 | 2027-12-03 | KESTREL ISSM | Filled the appointment register, generated from the register file, after finding it had never been updated. Filed the ISSM's 2026 letter, recorded the three ISSOs' letters, and linked the Appointment Letter Template. Recorded in decision CCB-2027-053. |
| 0.4 | 2028-06-03 | PMO ISSE | Recorded the program manager's approval of Section 1 with the KESTREL System Security Policy 1.0, set its scope, and generated the standards table from the policy framework |
| 0.5 | 2028-06-30 | PMO ISSE | Set the policy lifecycle in Section 1, rewrote Section 5 around the exception register, and moved the rules of behavior to their own page in Section 7. The AO approved Sections 5 and 7 |
| 0.6 | 2028-07-18 | PMO ISSE | Expanded policy retirement and supersession in Section 1 |

---

## Purpose and Scope

This charter is the single reference for KESTREL's governance leadership. It binds everything inside KESTREL's authorization boundary. That includes every KESTREL location, the fleet, and the performer laptops that hold source code. It binds every person with a KESTREL account, whether government, performer, partner, vendor, or CSSP. Each section revises on its own trigger, as Periodic Review and Revision lists.

---

## 1. Purpose, Scope, and Policy Framework

*Traces to GV-1.1.1, GV-1.1.2, GV-1.1.3, GV-2.1.1, GV-2.1.2, GV-2.1.3, and GV-2.1.4.*

**NIST Control Mapping:** PM-1 (partial).

**Tiers.** KESTREL's documents sit in three tiers beneath DoD issuances and the parent organization's enterprise policy. Each lower tier cites the tier above it by name and version.

| Tier | What it holds | Approved by |
|---|---|---|
| Policy | KESTREL's one system security policy | The program manager signs it |
| Standards | The governing plans: the AMP, CMP, VPMP, ASP, AISP, DMP, KMP, IRP, CP, SCRM plan, and ConMon plan, plus the privacy policy and the responsible AI policy | The Configuration Control Board, except the ConMon plan, which the AO approves |
| Procedures | The runbooks beneath each standard, such as the break-glass retrieval runbook | The ISSM |

**What each standard covers.** Each statement in the [KESTREL System Security Policy](System-Security-Policy) maps to the control family it satisfies and names the documents that hold its procedures. A change to the tailored control set can then be traced to the documents it touches, and a check holds the mapping to the SCTM. The table below is generated from the same file as the policy.

<!-- policy-map:start -->
| Document | Tier | Control families it carries |
|---|---|---|
| [KESTREL System Security Policy](System-Security-Policy) | Policy | Every family, as Section 3 of the policy maps |
| [Governance Program Charter](Governance-Program-Charter) | Standard | PL, PM |
| [Account Management Plan (AMP)](Account-Management-Plan) | Standard | AC, IA |
| [Configuration Management Plan (CMP)](Configuration-Management-Plan) | Standard | CM, MA, SC |
| [Vulnerability and Patch Management Plan (VPMP)](Vulnerability-and-Patch-Management-Plan) | Standard | RA, SI |
| [Risk Management Program Charter](Risk-Management-Program-Charter) | Standard | RA |
| [Application Security Plan (ASP)](Application-Security-Plan) | Standard | SA (supporting), SI (supporting) |
| [AI/ML Security Plan (AISP)](AI-ML-Security-Plan) | Standard | SA (supporting), SI (supporting), RA (supporting) |
| [Data Management Plan (DMP)](Data-Management-Plan) | Standard | MP (supporting), SC (supporting) |
| [Key Management Plan (KMP)](Key-Management-Plan) | Standard | SC |
| [Incident Response Plan (IRP)](Incident-Response-Plan) | Standard | IR |
| [Contingency Plan (CP)](Contingency-Plan) | Standard | CP |
| [Supply Chain Risk Management Plan (SCRM)](Supply-Chain-Risk-Management-Plan) | Standard | SA, SR |
| [Continuous Monitoring Plan (ConMon)](Continuous-Monitoring-Plan) | Standard | CA |
| [Privacy Program Charter and Policy](Privacy-Program-Charter-and-Policy) | Standard | PT |
| [AI/ML Governance Charter, including the responsible AI policy](AI-ML-Governance-Charter) | Standard | No 800-53 family. It sets the AI/ML Governance Review Board's criteria. |
| [Media Protection Procedures](Media-Protection-Procedures) | Standard | MP |
| [Security Awareness and Training Procedures](Security-Awareness-and-Training-Procedures) | Procedure | AT |
| The Security Team's logging procedures | Procedure | AU |
| [KESTREL Rules of Behavior](Rules-of-Behavior) | Standard | PL (supporting) |
<!-- policy-map:end -->

**Scope statements.** Each document names the locations and populations it binds, from the values the policy defines in its Section 2. The policy names the ground segment as KESTREL's control-system enclave and records that KESTREL has no air-gapped enclave. A standard may narrow its own scope but never widen it.

**Drafting.** The document's owner, named in the System Security Policy's document register, drafts it in Confluence from its tier's template. A standard starts from the SABER template for its plan type, such as the AMP template for the AMP. A procedure follows the step, owner, and evidence form of the standard it carries out. Every team the document names as performing a step contributes to the draft. A draft then completes three coordination steps, in order:

1. Each contributing team's lead concurs in the draft.
2. The PMO ISSE confirms the control mapping against the SCTM.
3. The ISSM reviews the draft before it goes for approval.

**Review and approval.** Every document is reviewed every year, within 365 days of the date of its current version. It is reviewed earlier on any of six triggers: a boundary change, a re-categorization, the AO's retailoring of the control set, a serious incident, an assessment finding against the document, or a significant change. A trigger covers the system security policy and every standard the change touches. The policy framework check reports each review that falls due within 30 days, and the ISSM sends that notice to the owner. A review that changes nothing still adds a row to the version history, so the page's date shows the review. The authority the tier table names approves each new version before it takes effect. The AO approves the ConMon plan and the rules of behavior.

**Publication.** An approved document is published in Confluence, whose page history is its version control. Every population the document binds reads it through a KESTREL account. Only the document's owner and the ISSM may publish a page, under the space's page restrictions. A generated page, such as the System Security Policy, is published only by the pipeline's service account from the reviewed main branch, over transfer path T10. Every page carries its version, date, and approving authority in its Document Control table, and a version history whose last row matches them. No path carries documents into the ground segment, so its stations hold printed copies of the documents that bind them. Each copy shows its version and date, and Fleet Operations' operations lead replaces it within 5 business days of a new version.

**Retirement.** A new version names the version it supersedes in its version history. The superseded version leaves Confluence's working space the day the new one is published, and is archived read-only for 6 years. A document retired with no successor names the document, decision, or change that ends the need for it. Either way, the authority that approves the tier approves the retirement, and every population the document binds is told. Fleet Operations' operations lead collects and destroys the ground segment's printed copies within 5 business days. Policies a machine can enforce are also written as code in GitLab, such as the admission and OPA policies. The code cites the document it enforces, and changes or is removed in the same merge request as that document. The policy framework register lists every retired document with its last version, date, and successor or reason.

---

## 2. Governance Roles, Responsibilities, and Appointments

*Traces to GV-1.2.1, GV-1.2.2, GV-1.2.3, GV-1.3.1, GV-1.3.2, and GV-1.3.3.*

**NIST Control Mapping:** PM-1 (partial) and PM-2 (partial).

| Role | Held by | Accountable for | Decides | Qualification |
|---|---|---|---|---|
| Authorizing Official (AO) | The government AO | Accepting KESTREL's residual risk | The authorization, and every risk or exception above the PMO ISSE's delegation | Appointed by the component |
| System owner | The program manager | KESTREL as a whole, under the AO | The system security policy, funding, and shutdown of a mission service | Government program manager |
| Information owners | Those CCSD Section 2 names, with the intelligence mission leads owning the mission data | The data their CCSD rows cover | Who may receive their data | Government |
| PMO ISSE | The program office's ISSE | The CCSD, the SADD, the SIP, and Certification to Field | Release approvals, and Very Low and delegated Low risks and exceptions | DoDM 8140.03 qualified for the ISSE work role |
| ISSM | The performer's ISSM, appointed by the program manager | The authorization package, the POA&M, ConMon, and incident response | Declaring incidents, and approving procedures and runbooks | DoDM 8140.03 qualified for the ISSM work role |
| ISSOs | Performer staff, appointed by the ISSM | Day-to-day compliance and investigation | Nothing beyond what the ISSM delegates | DoDM 8140.03 qualified for the ISSO work role |
| Security Control Assessor (SCA) | An independent assessor | Assessing KESTREL's controls for the AO | Assessment findings | Independent of the program |
| PSO | The parent organization's security office | Personnel and physical security, and spill reporting | Investigations, and releases of held spill copies with the AO | Appointed by the parent organization |
| Foreign disclosure officer | Program office staff | Releases to partner nations | Each release | Appointed under the program's disclosure authority |
| Privacy officer | Program office staff | Privacy compliance and breach reporting | Privacy assessments | Appointed by the program manager |
| Supply chain lead | Program office staff | Supply chain risk | Supplier assessments | Named in the SCRM plan |
| Team leads | Each performer team's lead | Their team's systems and backlog | Changes inside their own team's scope | Named by the performer |
| CSSP | The cyber defense service provider | Monitoring and first triage | Running pre-approved containment playbooks | Under its service agreement |

**Responsibility matrix.** The SSP holds KESTREL's responsibility matrix. It shows, for each governance activity, who performs it, who approves it, who is consulted, and who is informed. It records that the Security Team and the CSSP hold no administrative roles beyond the exceptions in Privileged Access Control (`ID-4.1`). The ISSM reviews it each year, and on any change of role holder, organization, contract, or boundary.

**Appointment letters.** The program manager appoints the ISSM, and the ISSM appoints each ISSO, by signed letter. Each letter states:

- The person and the role
- The KESTREL boundary it covers
- The authority it confers and the responsibilities the person accepts
- Its effective date
- The appointing official's and the appointee's signatures

The ISSM tracks every letter in Jira. A letter is reissued within 10 business days when its holder's position, the boundary, or the authority changes. A departing holder's letter is terminated on their last day, and the register is updated the same day.

Every letter follows the [Appointment Letter Template](Appointment-Letter-Template). Until Deprovisioning-on-Termination Automation (`ID-1.8.2`) carries the personnel trigger, the program manager's office opens a Jira issue to the ISSM for each change the day it is known.

**Appointment register.** The register lists each current holder of an appointed role, with the letter's date. It is generated from the [appointment register](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/register.yaml), which also keeps every superseded and terminated letter, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/appointments/check.py) holds it to this section.

<!-- appointments:start -->
| Role | Holder | Covers | Letter dated |
|---|---|---|---|
| ISSM | Marcus Oyelaran | The whole KESTREL boundary | [APPT-2026-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-1.3.2/APPT-2026-001.md), 2026-12-14 |
| ISSO | Priya Raman | The IL5 cloud | [APPT-2027-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-1.3.2/APPT-2027-001.md), 2027-12-03 |
| ISSO | Tomás Herrera | The mission data center and the alternate site | [APPT-2027-002](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-1.3.2/APPT-2027-002.md), 2027-12-03 |
| ISSO | Kendra Voss | The UAS fleet | [APPT-2027-003](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-1.3.2/APPT-2027-003.md), 2027-12-03 |
<!-- appointments:end -->

---

## 3. Security Governance and Steering Committee

*Traces to GV-1.4.1 and GV-1.4.2.*

**NIST Control Mapping:** PM-29 (partial) and PM-6 (partial).

**Purpose.** The steering committee settles what one team or the Configuration Control Board cannot. That includes cross-team disputes, risk questions above the board, and schedule conflicts with security work.

**Members.** The program manager chairs it. Its members are the chief engineer, the PMO ISSE, the ISSM, each team lead, and the intelligence mission leads. A quorum is the chair or the chief engineer as alternate, plus the PMO ISSE, the ISSM, and half the team leads.

**Cadence.** It meets monthly. The chair may call an out-of-cycle meeting within two business days for a decision that cannot wait.

**What it decides.**

| It decides | It recommends to the AO | It may not decide |
|---|---|---|
| Cross-team disputes over security work | Accepting any risk or exception above the PMO ISSE's delegation | Accepting risk, which belongs to the AO and the PMO ISSE under Risk Acceptance Process (`RK-1.4`) |
| Schedule conflicts, including a slip of up to 30 days on a security deliverable | A slip of more than 30 days on a deliverable the authorization depends on | Changing the CCSD's categorization or tailoring |
| Escalations from the Configuration Control Board | Any change to the authorization boundary | Overriding a Certification to Field decision |

**Relationships.** The committee advises the AO through the ISSM and the PMO ISSE. The Configuration Control Board escalates to it. The AI/ML Governance Review Board reports its decisions to it each quarter.

**Records.** Decisions and actions are tracked in Jira Service Management. A Splunk dashboard shows the security posture to the committee each month.

---

## 4. Configuration Control Board

*Traces to GV-1.5.1 and GV-1.5.2.*

**NIST Control Mapping:** CM-3 (partial).

**Purpose.** The board approves the changes and documents that most shape KESTREL's security.

**Members.** The chief engineer chairs it. Its standing members are the PMO ISSE, the ISSM, the Platform Team lead, and Fleet Operations' operations lead. The lead of any team with a change on the agenda joins them. A quorum is the chair or the PMO ISSE as alternate, plus the ISSM or an ISSO, and the Platform Team lead. A change that touches the fleet also needs the operations lead.

**Cadence.** It meets weekly. An emergency change may run before the board meets under the CMP's emergency path. The board reviews it within two business days, under Asset Lifecycle Change Control (`DI-2.2`).

**What it approves.**

- Changes to the shared rule base on the hubs, the alternate site firewall, and the SDN controller
- Changes to the identity provider
- New or changed interconnections
- Changes to a system prompt's roles and limits
- Every governing plan the AO does not approve

**Escalation.** A change Security Impact Analysis (`GV-5.11`) finds significant goes to the SCA and the AO before it is built. A dispute the board cannot settle, or a change needing a risk acceptance above Low, goes to the steering committee.

**Processes that route through it.** Asset Lifecycle Change Control (`DI-2.2`) sends its high-impact and contested changes here. So does the rule base change process under Network Centralization and Standardization (`NE-1.1`). Changes to system prompts and agent tool lists come through the AISP's change process.

---

## 5. Policy Exception Authority

*Traces to GV-2.2.1 and GV-2.2.2.*

**NIST Control Mapping:** None. The SABER leaves this outcome unmapped, since the exception path serves every policy rather than one control.

**Requesting an exception.** A team requests an exception through the Policy Exception request in Jira Service Management. The request names the requirement it departs from, the reason, the scope, the compensating measures, the owner, the team the requirement blocks, and an end date. A request without an end date is refused, and so is one that names no requirement, since either would change policy through the wrong channel.

**Approval.** The ISSM scores the risk the exception creates, and approval follows Risk Acceptance Process (`RK-1.4`) through an acceptance of source kind Policy exception.

| Risk | Approved by |
|---|---|
| Very Low | The PMO ISSE, under the AO's delegation |
| Low, outside CCSD rows 6, 8, 10, and 13 | The PMO ISSE, under the AO's delegation |
| Low in those rows, or anything higher | The AO |

The approver is never the team whose delivery the requirement blocks. No exception runs longer than one year from its approval, and a tool register may set a shorter term, such as the 90 days for branch protection.

**Where exceptions are held.** An exception a gate or scan reads stays in that tool's own register, beside the rule it relaxes, so the tool keeps enforcing its end date. Examples are the hardening waivers and the branch protection exceptions. Every other exception is held in the policy register. The [Policy Exception Register](Policy-Exception-Register) lists every exception from every register on one page, and a check holds them all to this section. A new tool register fails that check until it joins the index.

**At expiry.** The owner and the approver are notified 30 days before an exception ends. Before the end date, the owner remediates the departure, re-justifies the exception through a new request, or escalates it. An exception already renewed once goes to the steering committee before it is renewed again. An exception that reaches its end date unresolved fails the check, and one left to expire becomes an open finding.

---

## 6. Zero Trust Maturity and Roadmap

*Traces to GV-1.6.1, GV-1.6.2, and GV-1.6.3.*

**NIST Control Mapping:** None. The SABER leaves this outcome unmapped, since its basis is the DoW zero trust strategy rather than 800-53.

**Assessment.** Each year the PMO ISSE rates KESTREL against each pillar of the DoW zero trust reference architecture. The rating covers the cloud, the data center, the alternate site, and the ground segment. Every rating cites the implemented outcome that earns it, never an opinion. The first assessment runs in Phase 2, once enough of Protect is built to rate.

**Target.** KESTREL's target is the department's target level, on the department's timeline.

**Roadmap.** Each gap between a rating and the target becomes a Security Implementation Plan record. Each record has an owner, dependencies, and a target date. Progress goes to the steering committee each quarter. The roadmap is updated when a record closes, when the assessment reruns, or when the department revises its target.

| Pillar | Current rating | Target |
|---|---|---|
| User | First assessment in Phase 2 | Target level |
| Device | First assessment in Phase 2 | Target level |
| Application and workload | First assessment in Phase 2 | Target level |
| Data | First assessment in Phase 2 | Target level |
| Network and environment | First assessment in Phase 2 | Target level |
| Automation and orchestration | First assessment in Phase 2 | Target level |
| Visibility and analytics | First assessment in Phase 2 | Target level |

---

## 7. Rules of Behavior and Acceptable Use

*Traces to GV-2.4.1, GV-2.4.2, and GV-2.4.3.*

**NIST Control Mapping:** PL-4 (full) and PL-4(1) (full).

**The rules.** The [KESTREL Rules of Behavior](Rules-of-Behavior) are the one copy of the rules every user signs. They cover use for the role's work, CUI handling, incident reporting, authenticators, privacy, and monitoring. They also restrict social media, public posting, and outside sites, and forbid reusing a KESTREL identifier or authenticator elsewhere, as PL-4(1) requires. The ISSM owns them, and the AO approves each version.

**Signing before access.** Every person signs the current version before their account is enabled. A CAC holder signs with their CAC, a vendor engineer with their ECA certificate, and a partner user with their nation's PKI credential. The signed form is attached to the Account Enrollment request, or to the vendor's request, and an ISSO validates the signature before the request is approved. The enrollment and vendor account playbooks refuse to enable an account without that record. They write it to the account as the version signed, the date, and the request.

**Signing again.** Every user signs again every year, and within 30 days of a new version taking effect, through the Rules of Behavior Acknowledgment request in the service desk. Reminders go to the user and their team lead 30, 14, and 7 days before the due date. An account whose acknowledgment lapses is held and disabled in Active Directory through Ansible the next day, with every other account the person holds. A Tier 0 account is disabled by the Tier 0 administrators from a task the sweep opens. The account returns once the person signs the current version and no other hold keeps it out.

**Non-acknowledgment.** A lapse opens a task for the person's ISSO. A held person cannot sign in, so they sign the form and their team lead attaches it to the request on their behalf. If an account stays held for 30 days, the ISSO refers it to the team lead and the PSO, who decide whether the person still needs access.

**Violations.** The ISSM records each breach as a Rules of Behavior Violation in the service desk and may hold every account the person holds at once. A breach that looks deliberate also goes to insider threat analytics, and to incident response if information was exposed. The ISSM refers every violation to the PSO. The PSO decides any sanction with the person's government supervisor or performer management, which is where the matter leaves the security organization. Only the ISSM lifts a violation hold, after the PSO's decision.

---

## Appendix: Reference Data and Live Registers

**Governance Decision/Action Item Log** *(GV-1.4.3)*: Every steering committee decision and action item, with its owner, due date, and status, held in Jira Service Management. It is carried forward to each meeting until closed.

**Security Program Metrics/Posture Dashboard** *(GV-1.4.4)*: The leadership dashboard in Splunk. It draws on the risk register, the POA&M, compliance status, the AI inventory, and the detection and response metrics.

**Board Decision and Escalation Log** *(GV-1.5.3)*: Every change the Configuration Control Board approved, rejected, or escalated, held in Jira with its rationale and source process. It runs from Phase 1, since the board approves the first rule base and plans. The log is kept at [Configuration Control Board Decision Log](Configuration-Control-Board-Decision-Log).

**Policy Exception Register and Trend Report** *(GV-2.2.2 and GV-2.2.3)*: Every granted exception with its owner, approver, compensating measures, and end date, gathered from every register on the [Policy Exception Register](Policy-Exception-Register) page. Requests are held in Jira Service Management. From Phase 3, the ISSM reports exception trends to the steering committee each quarter.

**User Acknowledgment Record** *(GV-2.4.2)*: Each user's signed acknowledgment of the rules of behavior, held in Jira Service Management with the signed form. The version, date, and request of the latest signature are also written to the person's account, where the daily sweep reads them, under [`prerequisites.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.yaml).

---

## Approval

| Section | Approved by | Status |
|---|---|---|
| 1. Policy Framework | The program manager | Approved 2028-05-12, with the KESTREL System Security Policy 1.0 |
| 2. Roles, Responsibilities, and Appointments | The program manager, with the ISSM for the register | Approved 2027-02-10 |
| 3. Steering Committee | The program manager, with the AO's concurrence | Pending |
| 4. Configuration Control Board | The program manager, ratified by the steering committee at its first meeting | Approved 2027-01-06. Ratification is due when the steering committee first meets, in Phase 2. |
| 5. Policy Exception Authority | The AO, who sets the delegation | Approved 2028-06-30, under [CCB-2027-118](Configuration-Control-Board-Decision-Log) |
| 6. Zero Trust Maturity and Roadmap | The PMO ISSE, reported to the steering committee | Pending |
| 7. Rules of Behavior and Acceptable Use | The AO | Approved 2028-06-30, with the KESTREL Rules of Behavior 1.0, under [CCB-2027-118](Configuration-Control-Board-Decision-Log) |

**Circulated To:** the steering committee, the Configuration Control Board, the AI/ML Governance Review Board, the ISSOs, and every team lead.

---

## Periodic Review and Revision

Each section revises on its own trigger:

- **Policy framework:** each document's yearly review, and a boundary change, a re-categorization, the AO's retailoring, or a serious incident
- **Roles and appointments:** each year, and on any change of role holder, organization, contract, or boundary
- **Steering committee and board:** when membership, scope, or a decision threshold changes
- **Exception authority:** when the AO changes the delegation or the risk tolerance bands
- **Zero trust roadmap:** each yearly assessment, and when the department revises its target
- **Rules of behavior:** each year with the yearly review, and whenever the rules change
