> **Notional system.** KESTREL is fictional. This page stands in for a governing document in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Governance Program Charter.

# KESTREL Governance Program Charter

This charter sets out how KESTREL is governed. It covers KESTREL's policies, its security roles, and the two bodies that decide. It also covers exceptions, the zero trust roadmap, and the rules every user signs. It carries out the design decisions in the [Governance section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md). The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/11-governance.md) is the record of each product selection.

**NIST Control Mapping:** None for the charter as a whole. It bundles several Governance outcomes for the leaders who read them, and each section carries its own mapping.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Charter Version | 0.10.1 |
| Date | 2030-06-17 |
| Prepared By | PMO ISSE, with the ISSM, the program manager, and the chief engineer |
| Approved By | Each section's own authority, as listed under Approval |
| Source SADD Version | 0.5 |
| Source SIP Version | 0.3 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | PMO ISSE | Initial draft |
| 0.2 | 2027-08-04 | PMO ISSE | Recorded the approval of Sections 2 and 4. Section 4 is approved by the program manager until the steering committee first meets, since the board had to be chartered before its first decision. |
| 0.3 | 2027-12-03 | KESTREL ISSM | Filled the appointment register, generated from the register file, after finding it had never been updated. Filed the ISSM's 2026 letter, recorded the three ISSOs' letters, and linked the Appointment Letter Template. Recorded in decision CCB-2027-053. |
| 0.4 | 2028-06-03 | PMO ISSE | Recorded the program manager's approval of Section 1 with the KESTREL System Security Policy 1.0, set its scope, and generated the standards table from the policy framework |
| 0.5 | 2028-06-30 | PMO ISSE | Set the policy lifecycle in Section 1, rewrote Section 5 around the exception register, and moved the rules of behavior to their own page in Section 7. The AO approved Sections 5 and 7 |
| 0.6 | 2028-07-18 | PMO ISSE | Expanded policy retirement and supersession in Section 1 |
| 0.7 | 2028-10-18 | PMO ISSE | Approved Section 3, the steering committee, with its membership, decision authority, decision log, and posture dashboard |
| 0.8 | 2028-12-31 | PMO ISSE | Added the privacy officer appointment to Section 2, the zero trust assessment and roadmap to Section 6, and steering committee meeting SC-2028-05 with decisions GOV-2028-017 and GOV-2028-018 to Section 3 |
| 0.9 | 2029-02-17 | PMO ISSE | Added the policy as code index to Section 1 and exception trend reporting to Section 5 |
| 0.10 | 2029-06-22 | PMO ISSE | Added the policy-to-control gap analysis to Section 1 |
| 0.10.1 | 2030-06-17 | PMO ISSE | The annual review, held with the program manager and the ISSM, with no change needed to any section |

---

## Purpose and Scope

This charter is the single reference for KESTREL's governance leadership. It binds everything inside KESTREL's authorization boundary. That includes every KESTREL location, the fleet, and the performer laptops that hold source code. It binds every person with a KESTREL account, whether government, performer, partner, vendor, or CSSP. Each section revises on its own trigger, as Periodic Review and Revision lists.

---

## 1. Purpose, Scope, and Policy Framework

*Traces to GV-1.1.1, GV-1.1.2, GV-1.1.3, GV-2.1.1, GV-2.1.2, GV-2.1.3, GV-2.1.4, GV-2.1.5, and GV-2.1.6.*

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
| [Audit and Accountability Procedures, CMP Section 15](Configuration-Management-Plan) | Procedure | AU |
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

**Policy-to-control gap analysis.** *Traces to GV-2.1.6.* Once a year, and after any retailoring of the control set, the compliance review assistant compares each document in the policy map with the controls it carries. It runs as the alert triage assistant's policy-gap task, through the AI gateway. For the policy and each standard, it reads every section beside the NIST catalog text of each control the document carries. It names each control part a section addresses, with a quoted passage. A script, not the model, lists each part no verified passage addresses as a gap. The document's owner and the ISSM accept or reject each gap within 60 days, and an accepted gap is closed by a revision to the document under the review procedure above. The results are filed in [`gap-analysis.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/gap-analysis.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/gap.py) holds every decision to its owner.

**Policy as code.** *Traces to GV-2.1.5.* A statement a system can evaluate is written as code that its enforcement point reads directly, rather than as prose an engineer transcribes. Such a statement names a checkable value, such as a permitted region, a required tag, a minimum TLS version, or an admission rule. The [policy as code index](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/as-code.yaml) (`tools/policy/as-code.yaml`) lists each one with the standard and section that state it, the values a machine checks, and the Azure Policy, OPA, and Gatekeeper files that enforce it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check_as_code.py) fails when a policy file enforces no indexed statement, when a statement's phrase leaves its section, or when a value it names no longer appears in the code. Each policy file also cites the activity it implements, so an assessor can follow a rule from the standard to the code and back. The index excludes fielded controllers, since no policy engine runs on a station or an aircraft. Their machine-enforceable rules are the IEC 62443 conduit rules in the CMP's Section 8.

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
| Privacy officer | Program office staff, appointed by the program manager | Privacy compliance and breach reporting | Privacy assessments and disputed corrections | Appointed by letter, with stated time for the role |
| Supply chain lead | Program office staff | Supply chain risk | Supplier assessments | Named in the SCRM plan |
| Team leads | Each performer team's lead | Their team's systems and backlog | Changes inside their own team's scope | Named by the performer |
| CSSP | The cyber defense service provider | Monitoring and first triage | Running pre-approved containment playbooks | Under its service agreement |

**Responsibility matrix.** The SSP holds KESTREL's responsibility matrix. It shows, for each governance activity, who performs it, who approves it, who is consulted, and who is informed. It records that the Security Team and the CSSP hold no administrative roles beyond the exceptions in Privileged Access Control (`ID-4.1`). The ISSM reviews it each year, and on any change of role holder, organization, contract, or boundary.

**Appointment letters.** The program manager appoints the ISSM and the privacy officer, and the ISSM appoints each ISSO, by signed letter. Each letter states:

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
| ISSM | Marcus Oyelaran | The whole KESTREL boundary | [APPT-2026-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2026-001.md), 2026-12-14 |
| ISSO | Priya Raman | The IL5 cloud | [APPT-2027-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2027-001.md), 2027-12-03 |
| ISSO | Tomás Herrera | The mission data center and the alternate site | [APPT-2027-002](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2027-002.md), 2027-12-03 |
| ISSO | Kendra Voss | The UAS fleet | [APPT-2027-003](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2027-003.md), 2027-12-03 |
| Privacy officer | Mei Hartigan | The personal information KESTREL holds anywhere in its boundary | [APPT-2028-001](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/APPT-2028-001.md), 2028-12-13 |
<!-- appointments:end -->

---

## 3. Security Governance and Steering Committee

*Traces to GV-1.4.1, GV-1.4.2, GV-1.4.3, and GV-1.4.4.*

**NIST Control Mapping:** PM-29 (partial) and PM-6 (partial).

**Purpose.** The steering committee settles what one team or the Configuration Control Board cannot. That includes cross-team disputes, risk questions above the board, and schedule conflicts with security work. It is KESTREL's risk executive function, with a view across every team, while the parent organization appoints the senior official for risk above it.

**Members.** The program manager chairs it, and membership is by position, so a change of holder changes nothing here. The tables below are generated from the [steering committee register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/steering.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_steering.py) holds the register to this section and to the risk charter.

<!-- steering:start -->
| Position | Role on the committee |
|---|---|
| Program manager | Chairs the committee and owns the decision |
| Chief engineer | Alternate chair, and chairs the Configuration Control Board |
| PMO ISSE | Ties each decision to the SADD and the CCSD, and holds the AO's delegation for the lowest risk bands |
| ISSM | Brings the risk register, the POA&M, and incidents, and advises the AO |
| Team leads | Each performer team's lead, who commits the team's capacity |
| Intelligence mission leads | Speak for the mission processes and the information they own |

**Quorum.** The program manager or the chief engineer as alternate, plus the PMO ISSE and the ISSM. It also needs at least half of the 8 team leads (Platform Team, IT Operations, Fleet Operations, Data Team, ML Team, Mission Team 1, Mission Team 2, Security Team).

| Matter | The committee decides | It recommends or refers | It may never |
|---|---|---|---|
| Risk | Treatment priority and resourcing for any risk on the register | Accepting any risk the ladder gives the AO, under the risk charter's acceptance-authority table | Accepting risk, which belongs to the AO and the PMO ISSE under the Risk Acceptance Process |
| Schedule | A slip of up to 30 days on a security deliverable | A longer slip: recommended to the AO when the authorization depends on the deliverable, and decided by the committee otherwise | Changing the CCSD's categorization or tailoring |
| Cost | A reallocation of up to $250,000 (Notional) | A larger one: referred to the program manager's acquisition chain, since the AO decides no funding | Overriding a Certification to Field decision |

**What the AO keeps.** The committee recommends on these and never decides them:

- Accepting any risk the acceptance ladder gives the AO
- The authorization decision and its conditions
- Any change to the authorization boundary
- Changing the CCSD's categorization or tailoring
- The delegation that lets the PMO ISSE accept the lowest bands

| Forum | Relationship |
|---|---|
| The government AO | The committee advises the AO through the ISSM and the PMO ISSE, and records each recommendation as a decision item |
| Configuration Control Board | Escalates disputes it cannot settle and changes needing a risk acceptance above Low. The committee ratified the board's charter at its first meeting |
| AI/ML Governance Review Board | Reports its decisions each quarter and escalates conditions past due |
| SCRM team | Escalates a supplier finding the supplier will not close |
| Weekly remediation forum | Escalates a deviation from the remediation ranking it cannot approve, under Section 5 of the Risk Management Program Charter |
| Risk register quarterly review | Reports the register each quarter and escalates what the review cannot settle |
<!-- steering:end -->

**Thresholds.** Risk follows the risk charter's acceptance-authority table, which governs if this section ever disagrees with it. The committee sets treatment priority and resourcing for any risk, but accepts none. The schedule and cost thresholds are the program manager's own authority within the program's budget.

**Cadence.** It meets monthly. Between meetings, the ISSM brings an item that cannot wait to the chair, who calls an out-of-cycle meeting within two business days. A risk acceptance never waits for a meeting, since it goes straight to its authority under the Risk Acceptance Process (`RK-1.4`).

**Decisions and actions.** Every decision and action item is recorded in Jira Service Management with its owner, due date, and status. Each meeting carries forward every item still open, until it closes. An item that resolves into an accepted risk goes to the Risk Acceptance Process and names the acceptance, so it inherits an expiration date. This log is the Governance Decision/Action Item Tracking that the risk register, the supplier register, the AI/ML Governance Review Board, and the Configuration Control Board name as their escalation path. The check fails on an escalation from any of them with no item, an open item past its due date, or a meeting that drops an open item.

**Posture reporting.** Each meeting opens with the leadership posture dashboard in Splunk. It shows the risk register, the POA&M, compliance status, the AI governance measures, and detection and response, each drawn from the record that owns it rather than recomputed.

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

*Traces to GV-2.2.1, GV-2.2.2, and GV-2.2.3.*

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

**Trends.** *Traces to GV-2.2.3.* Each quarter from 2029-06-30, the ISSM reports the exception population to the steering committee. The report groups every exception by the requirement it departs from, its control family, its owner, its age, and its renewal count. Grouping by requirement rather than requester shows when one requirement keeps needing exceptions, which points at the requirement rather than the teams. A requirement or family holding three exceptions, or one exception renewed three times, is a design signal the committee sends to the requirement's owner. The report feeds the leadership posture dashboard, and the ISSM files it in the policy register, where a check fails a quarter that goes unreported.

---

## 6. Zero Trust Maturity and Roadmap

*Traces to GV-1.6.1, GV-1.6.2, and GV-1.6.3.*

**NIST Control Mapping:** None. The SABER leaves this outcome unmapped, since its basis is the DoW zero trust strategy rather than 800-53.

**Assessment.** Each year the PMO ISSE rates KESTREL against each capability of the seven pillars of the DoW zero trust reference architecture. The rating covers the cloud, the data center, the alternate site, and the ground segment, and the aircraft are rated through their ground segment. Every capability names the SADD outcomes that deliver its target level and those that take it to advanced. A rating rests only on outcomes whose stories are Done on the board, never on an opinion. Where the ground segment cannot host a capability, such as endpoint management on OT stations, the rating there rests on a named outcome instead and is recorded as such.

**Target.** KESTREL's target is the department's target level, on the department's timeline. The department's date for target level has passed, so every gap below is already late against it. The steering committee takes the roadmap as a decision at its first meeting of 2029 for that reason.

**Roadmap.** Each capability below target becomes one roadmap entry. An entry names the outcomes still to be built, which are already Security Implementation Plan records, so the entry is their story. Each entry has the owning team, a rank that follows the SIP's dependencies, and the date the SIP phase finishes those outcomes. An entry no phase funds goes to the risk register with a review date. The roadmap is carried into the SIP's GV-1.6 record.

**Tracking.** Progress goes to the steering committee each quarter. An entry closes when its outcomes are Done on the board, and the check fails until the closure is recorded and the capability re-rated. The assessment is re-run each year against the department's current target, since that target moves. The [zero trust register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/zero-trust.yaml) holds the mapping, the ratings, and the roadmap, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_zero_trust.py) in the Validate infrastructure workflow writes the tables below.

<!-- zero-trust:start -->
The assessment of 2030-08-31 rated 45 capabilities across the seven pillars. 43 are at target level or beyond, and 2 are below it.

| Pillar | Capabilities | Advanced | Target | Partial | Not met |
|---|---|---|---|---|---|
| User | 9 | 6 | 3 | 0 | 0 |
| Device | 7 | 5 | 1 | 1 | 0 |
| Application and Workload | 5 | 4 | 0 | 1 | 0 |
| Data | 7 | 2 | 5 | 0 | 0 |
| Network and Environment | 4 | 3 | 1 | 0 | 0 |
| Automation and Orchestration | 7 | 2 | 5 | 0 | 0 |
| Visibility and Analytics | 6 | 1 | 5 | 0 | 0 |

| Rank | Entry | Capability | Rated | Outcomes to finish | Owner | Target |
|---|---|---|---|---|---|---|
| 1 | ZT-01 | 1.5 Identity Federation and User Credentialing | Target | ID-1.2 | IT Operations | 2029-06-30 |
| 2 | ZT-02 | 7.2 Security Information and Event Management | Target | DE-3.1 | Security Team | 2029-12-31 |
| 3 | ZT-03 | 2.5 Partially and Fully Automated Asset | Advanced | DI-4.8 | IT Operations, with the Platform Team and Fleet Operations | 2029-06-30 |
| 4 | ZT-04 | 6.2 Critical Process Automation | Target | ID-1.8 | IT Operations | 2029-06-30 |
| 5 | ZT-05 | 6.3 Machine Learning | Target | DE-1.6 | Security Team | 2029-06-30 |
| 6 | ZT-06 | 7.4 User and Entity Behavior Analytics | Target | DE-1.6 | Security Team | 2029-06-30 |
| 7 | ZT-07 | 2.7 Endpoint and Extended Detection and Response | Advanced | DI-5.4, DI-5.5 | Platform Team, with the Security Team | 2029-12-31 |
| 8 | ZT-08 | 6.4 Artificial Intelligence | Target | DE-1.3 | Security Team | 2029-12-31 |
| 9 | ZT-09 | 7.3 Common Security and Risk Analytics | Target | DE-1.3 | Security Team | 2029-12-31 |
| 10 | ZT-10 | 7.5 Threat Intelligence Integration | Target | DE-1.3 | Security Team | 2029-12-31 |
| 11 | ZT-11 | 2.6 Unified Endpoint Management and Mobile Device Management | Partial | DI-3.2 | Platform Team | 2031-06-30 |
| 12 | ZT-12 | 3.3 Software Risk Management | Partial | AP-5.12 | Platform Team, with the owning teams | 2031-06-30 |
<!-- zero-trust:end -->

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

**Governance Decision/Action Item Log** *(GV-1.4.3)*: Every steering committee decision and action item, with its owner, due date, and status, held in Jira Service Management and exported to the [register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/steering.yaml). It is carried forward to each meeting until closed. The four supplier decisions the program manager took as interim chair before the first meeting are entered too, and the first meeting ratified them.

<!-- steering-items:start -->
| Item | Kind | What | Source | Owner | Due | Status |
|---|---|---|---|---|---|---|
| GOV-2028-001 | Decision | The aircraft manufacturer will not deliver a flight control firmware SBOM before the 2028 production block | SCRM-4 | Dana Whitfield, program manager | 2027-09-30 | Closed at SC-2028-01 |
| GOV-2028-002 | Action | The PSO's review of Nozomi Networks' foreign parent with DCSA, which passed its 2028-05-31 date without a result | SCRM-15 | Nadia Okafor, supply chain lead, with the PSO | 2029-03-31 | Closed at SC-2029-04 |
| GOV-2028-003 | Action | Infoblox's answer on a hashed NIOS SBOM, which passed its 2028-06-30 date | SCRM-11 | Nadia Okafor, supply chain lead | 2029-02-28 | Closed at SC-2029-03 |
| GOV-2028-004 | Action | CyberArk and Palo Alto Networks now share a parent, so one company is behind both the firewalls and privileged access | SCRM-16 | Nadia Okafor, supply chain lead | 2029-12-15 | Closed at SC-2029-13 |
| GOV-2028-005 | Decision | Ratify the Configuration Control Board's charter, approved by the program manager in 2027 pending this committee | Governance Program Charter Section 4 | Dana Whitfield, program manager | 2029-02-28 | Closed at SC-2028-01 |
| GOV-2028-006 | Decision | Adopt the committee's charter, cadence, and decision tiers, and recommend them to the AO for concurrence | Governance Program Charter Section 3 | Dana Whitfield, program manager | 2029-02-28 | Closed at SC-2028-01 |
| GOV-2028-007 | Action | The threat model POA&M item is Delayed after two rebaselines, and the seven platform models it needs are not yet modeled | RISK-2028-003 | Jordan Ellery, PMO ISSE | 2029-02-28 | Closed at SC-2028-05 |
| GOV-2028-008 | Action | The analyst assistant's two board conditions passed 2028-09-30 unmet, since the foundation model deployment they are tested on is not built | AIRB-2027-003 | Ingrid Solberg, ML Team lead, with Mission Team 1's mission lead | 2030-09-30 | Open |
| GOV-2028-009 | Action | The coding agent's board condition on OPA-authorized memory writes passed 2028-09-30 unmet, since the memory store and its policy are not built | AIRB-2027-004 | Owen Pritchard, Platform Team lead | 2029-07-31 | Closed at SC-2029-08 |
| GOV-2028-010 | Decision | Renew the east-west threat prevention alert window a third time, past its 2028-10-31 end, since an exception renewed once comes here before it is renewed again | threat-prevention CCB-2027-097 | Kendra Voss, ISSO, Security Team | 2029-01-31 | Closed at SC-2028-02 |
| GOV-2028-011 | Decision | The threat model POA&M item will miss its 2028-10-31 milestone, its third slip, since the PMO ISSE's review time keeps going to board packages | RISK-2028-003 | Dana Whitfield, program manager | 2028-12-15 | Closed at SC-2028-02 |
| GOV-2028-012 | Decision | The Arizona rebuild prerequisites will miss their 2028-11-15 milestone, its third slip, and condition C2 rests on them | RISK-2028-001 | Dana Whitfield, program manager | 2028-12-05 | Closed at SC-2028-03 |
| GOV-2028-013 | Decision | The validated module confirmations will miss their 2028-11-15 milestone, its third slip, and condition C3 rests on them | RISK-2028-002 | Dana Whitfield, program manager | 2028-12-08 | Closed at SC-2028-03 |
| GOV-2028-014 | Decision | Review the risk appetite statement at its first annual review, due 2028-11-18 | Risk Management Program Charter Section 2 | Dana Whitfield, program manager | 2028-11-18 | Closed at SC-2028-03 |
| GOV-2028-015 | Decision | The Arizona rebuild prerequisites will miss their 2028-12-05 milestone, a fourth slip, which puts the failover exercise after condition C2's 2028-12-31 date | RISK-2028-001 | Dana Whitfield, program manager | 2028-11-30 | Closed at SC-2028-04 |
| GOV-2028-016 | Decision | The Platform Team holds fifteen board conditions due 2028-11-30, four of them on a third miss, because its engineers are on the Arizona backups | The 2028-10 decision log review | Dana Whitfield, program manager | 2028-11-30 | Closed at SC-2028-04 |
| GOV-2028-017 | Decision | The seven platform threat models will miss their 2028-12-15 milestone, the item's fourth slip, and none of the ten models has reached the register | RISK-2028-003 | Dana Whitfield, program manager | 2028-12-14 | Closed at SC-2028-05 |
| GOV-2028-018 | Decision | Five cryptographic uses with no validated module, and the RHEL crypto policy change, will miss their 2028-12-22 replacement milestone, which puts POAM-2028-003 past condition C3's 2028-12-31 date | RISK-2028-002 | Dana Whitfield, program manager | 2028-12-14 | Closed at SC-2028-05 |
| GOV-2029-019 | Decision | The GitLab and Artifactory backup milestone slipped from 2029-01-12 to 2029-02-20, leaving POAM-2028-002 one day of margin before condition C2 | RISK-2028-001 | Dana Whitfield, program manager | 2029-01-29 | Closed at SC-2029-01 |
| GOV-2029-020 | Decision | The Confluence threat model re-run missed its third date, and POAM-2028-005's completion moved to 2029-04-30 | RISK-2028-004 | Dana Whitfield, program manager | 2029-01-29 | Closed at SC-2029-01 |
| GOV-2029-021 | Decision | The zero trust roadmap, all of whose entries finish after the department's target date | Governance Program Charter Section 6 and tools/governance/zero-trust.yaml | Jordan Ellery, PMO ISSE | 2029-01-29 | Closed at SC-2029-01 |
| GOV-2029-022 | Decision | Whether the Phase 4 refit adds a commercial low earth orbit satellite terminal for beyond line of sight command and control | RISK-2029-105 | Ruth Castellanos, chief engineer | 2029-02-16 | Closed at SC-2029-02 |
| GOV-2029-023 | Decision | The seven platform threat models missed 2029-03-15, their fifth slip, and POAM-2028-004's completion moved to 2029-06-30 | RISK-2028-003 | Dana Whitfield, program manager | 2029-03-27 | Closed at SC-2029-04 |
| GOV-2029-024 | Action | The imagery sanitizing use case's two board conditions, the person-detection recall and the foreign disclosure officer's sample, could not be met by their 2029-03-31 date | AIRB-2027-005 | Ingrid Solberg, ML Team lead, with the foreign disclosure officer | 2030-10-31 | Open |
| GOV-2029-025 | Action | The onboard detection use case's two fielding conditions, the OT-adjacent risk assessment and the signed boundary diagram, could not be met by their 2029-03-31 date | AIRB-2027-006 | Ingrid Solberg, ML Team lead, with the fleet ISSO | 2030-10-31 | Open |
| GOV-2029-026 | Action | The mission-planning agent's three fielding conditions could not be met by their 2029-03-31 date | AIRB-2027-007 | Ingrid Solberg, ML Team lead, with Mission Team 2's mission lead and the fleet ISSO | 2030-10-31 | Open |
| GOV-2029-027 | Decision | The 2029-03 decision log review found 116 board conditions due by 2029-03-31 still open, most of them Platform Team live confirmations | The 2029-03 decision log review | Dana Whitfield, program manager | 2029-03-27 | Closed at SC-2029-04 |
| GOV-2029-028 | Decision | Eleven of POAM-2028-005's eighteen Confluence findings missed 2029-04-13, and its completion moved to 2029-06-30 | RISK-2028-004 | Dana Whitfield, program manager | 2029-04-26 | Closed at SC-2029-05 |
| GOV-2029-029 | Decision | The 135 board conditions due by 2029-06-30 are still open, and the package they were to join as open items was not submitted on 2029-06-16 | The chief engineer | Dana Whitfield, program manager | 2029-06-26 | Closed at SC-2029-07 |
| GOV-2029-030 | Decision | Bastille has still sent no SBOM for its sensor software, so SCRM-25 passed its 2029-09-30 date | SCRM-25 | Dana Whitfield, program manager | 2029-10-30 | Closed at SC-2029-11 |
| GOV-2030-031 | Decision | Contrast has still sent no SBOM for the TeamServer, its agents, or the agent operator, so SCRM-26 passed its 2030-03-31 date | SCRM-26 | Dana Whitfield, program manager | 2030-04-28 | Closed at SC-2030-04 |
| GOV-2030-032 | Decision | The penetration testing provider still owes its CUI certifications and its PT-2029-01 answers, so SCRM-28 passed its 2030-07-31 date | SCRM-28 | Dana Whitfield, program manager | 2030-08-02 | Closed at SC-2030-08 |

Meetings held: SC-2028-01 (2028-10-06), SC-2028-02 (2028-10-30), SC-2028-03 (2028-11-14), SC-2028-04 (2028-11-29), SC-2028-05 (2028-12-14), SC-2029-01 (2029-01-29), SC-2029-02 (2029-02-16), SC-2029-03 (2029-02-26), SC-2029-04 (2029-03-27), SC-2029-05 (2029-04-26), SC-2029-06 (2029-05-29), SC-2029-07 (2029-06-26), SC-2029-08 (2029-07-30), SC-2029-09 (2029-08-28), SC-2029-10 (2029-09-25), SC-2029-11 (2029-10-30), SC-2029-12 (2029-11-27), SC-2029-13 (2029-12-27), SC-2030-01 (2030-01-28), SC-2030-02 (2030-02-25), SC-2030-03 (2030-03-26), SC-2030-04 (2030-04-28), SC-2030-05 (2030-05-27), SC-2030-06 (2030-06-25), SC-2030-07 (2030-07-28), SC-2030-08 (2030-08-02).
<!-- steering-items:end -->

**Security Program Metrics/Posture Dashboard** *(GV-1.4.4)*: The [leadership posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/leadership-posture.yaml) in Splunk. It reads the risk register, the POA&M, the compliance status store, the AI/ML Governance Posture Report's measures, the detection queue, and this log, and recomputes none of them.

**Board Decision and Escalation Log** *(GV-1.5.3)*: Every change the Configuration Control Board approved, rejected, or escalated, held in Jira with its rationale and source process. It runs from Phase 1, since the board approves the first rule base and plans. The log is kept at [Configuration Control Board Decision Log](Configuration-Control-Board-Decision-Log).

**Policy Exception Register and Trend Report** *(GV-2.2.2 and GV-2.2.3)*: Every granted exception with its owner, approver, compensating measures, and end date, gathered from every register on the [Policy Exception Register](Policy-Exception-Register) page. Requests are held in Jira Service Management. The quarterly trend report, from 2029-06-30, is filed in [`register.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml) and grouped on the same page.

**User Acknowledgment Record** *(GV-2.4.2)*: Each user's signed acknowledgment of the rules of behavior, held in Jira Service Management with the signed form. The version, date, and request of the latest signature are also written to the person's account, where the daily sweep reads them, under [`prerequisites.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.yaml).

---

## Approval

| Section | Approved by | Status |
|---|---|---|
| 1. Policy Framework | The program manager | Approved 2028-05-12, with the KESTREL System Security Policy 1.0 |
| 2. Roles, Responsibilities, and Appointments | The program manager, with the ISSM for the register | Approved 2027-02-10 |
| 3. Steering Committee | The program manager, with the AO's concurrence | Approved 2028-10-18, under [CCB-2027-146](Configuration-Control-Board-Decision-Log) |
| 4. Configuration Control Board | The program manager, ratified by the steering committee at its first meeting | Approved 2027-01-06, and ratified by the steering committee at its first meeting, SC-2028-01 |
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
