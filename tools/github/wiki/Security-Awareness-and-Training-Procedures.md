> **Notional system.** KESTREL is fictional. This page stands in for the ISSM's training procedures in KESTREL's self-hosted Confluence. Its names, identifiers, and decisions are invented to show completed procedures.

# KESTREL Security Awareness and Training Procedures

These procedures set the training every KESTREL user completes, the role-based curricula for higher-consequence roles, and how completion is tracked and enforced. They are the procedure tier beneath the KESTREL System Security Policy's AT statement, which requires every user to be trained before receiving access and each year after. They carry out the Security Awareness and Training Program design in the [Governance](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/11-governance.md) section of the SADD.

**NIST Control Mapping:** AT-1 (partial), AT-2 (full), AT-2(2) (full), AT-2(3) (full), AT-2(4) (full), AT-3 (full), and AT-4 (full), held through GV-2.3. The system security policy holds the policy half of AT-1, and these procedures hold the procedures half.

**How it is kept.** The courses, curricula, and enforcement settings are kept in [`infra/identity/training.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_training.py) in the Validate infrastructure workflow holds the file to the entitlement catalog, the privileged role catalog, the enrollment register, the privacy charter, the DMP, and this page.

> **Phasing.** The baseline courses, the reporting briefing, and every curriculum apply from Phase 1. The curriculum for UAS operators and OT maintainers is written in Phase 1, before the spare aircraft arrives in Phase 2 and those roles are first filled. Simulated phishing exercises are inherited from the parent organization's and the performer's email programs, and KESTREL's own pretexted reset test of IT Operations follows in Phase 2.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Procedure Version | 1.3.1 |
| Date | 2030-06-24 |
| Prepared By | Security Team (ISSM), with IT Operations for tracking and enforcement |
| Approved By | ISSM Marcus Oyelaran |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.0 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-06-30 | Security Team (ISSM) | Initial procedures, recorded in decision [CCB-2027-119](Configuration-Control-Board-Decision-Log). Sets the baseline courses, the role-based curricula, and completion tracking and enforcement (GV-2.3.1, GV-2.3.3, and GV-2.3.4) |
| 1.1 | 2028-09-11 | Security Team (ISSM) | Added the simulated social engineering exercise as Section 4 |
| 1.2 | 2028-11-06 | Security Team (ISSM) | Added the responsible AI policy to the role-based curricula and the reporting briefing |
| 1.3 | 2029-06-27 | Security Team (ISSM) | Annual review. Coded each qualified curriculum's positions to their DCWF work roles, and added the work role and qualification date to the completion record |
| 1.3.1 | 2030-06-24 | Security Team (ISSM) | The annual review of the baseline courses and the role-based curricula, with no change needed. Approved by the ISSM |

---

## Purpose and Scope

These procedures bind every person who holds a KESTREL account, in every location the system security policy names. They cover DoD's baseline courses, which KESTREL tracks but does not write, and KESTREL's own briefing and curricula, which KESTREL writes and delivers. Partner users are trained by their own nation under its memorandum of agreement, and the sponsor attests to it. The CSSP and the penetration testing provider train and qualify their own staff under their agreements, so their analysts and testers take the baseline courses but no KESTREL curriculum.

---

## 1. Baseline Security Awareness Training

*Traces to GV-2.3.1.*

Every user completes three baseline courses. DoD delivers the first two on Joint Knowledge Online, and KESTREL writes none of their content. The DoD courses are complete before the account is enabled, and the briefing is complete before any role is provisioned.

| Course | Delivered by | First due | Repeated |
|---|---|---|---|
| DoD Cyber Awareness Challenge | DoD, on Joint Knowledge Online | Before the account is enabled | Every 12 months |
| DoD Mandatory Controlled Unclassified Information Training | DoD, on Joint Knowledge Online | Before the account is enabled | Every 12 months |
| KESTREL Security Reporting Briefing | Security Team (ISSM), on the Confluence training page | Before any role is provisioned | Every 12 months |

**What the DoD courses teach.** KESTREL relies on the DoD Cyber Awareness Challenge for the recognition of insider threat indicators, social engineering, social mining, suspicious communications, and anomalous system behavior. The CUI course covers marking, handling, and privacy awareness.

**What KESTREL adds.** DoD's courses cannot know KESTREL's reporting paths, so the briefing teaches only those. A suspected incident or spill goes to the on-call security analyst. Insider threat indicators go to the PSO. Suspicious communications and anomalous system behavior go to the service desk's security queue. AI output that breaks the responsible AI policy, such as a summary asserting what its records do not show, goes to the same queue. The ISSM refreshes the briefing each year, and after any incident a user could have recognized and reported sooner.

**Where it runs.** A newly enabled account may sign in and reach the training and rules of behavior pages, and nothing else (AMP Section 4). The briefing sits on that training page.

---

## 2. Role-Based Specialized Training

*Traces to GV-2.3.3.*

Each higher-consequence role completes a curriculum before the role is provisioned and every 12 months after. A role is an entitlement bundle from the AMP's catalog or a privileged tier from its role catalog. Each curriculum's owner writes it against what the role actually touches, and has it ready before the first person fills the role.

| Curriculum | Owner | Roles | Ready by |
|---|---|---|---|
| Privileged Administration at KESTREL | Platform Team (Tier 0 administrators) | Every Tier 0 and Tier 1 privileged group | Phase 1 |
| Security Roles at KESTREL | Security Team (ISSM) | Security Team | Phase 1 |
| Secure Development on the KESTREL Pipeline | Platform Team | Software developers, data scientists and ML engineers | Phase 1 |
| Building and Operating KESTREL's Models and Data | ML Team | Data scientists and ML engineers, data engineers and stewards | Phase 1 |
| Service Desk Identity Verification | IT Operations | IT Operations staff | Phase 1 |
| Handling Personal Information at KESTREL | Program Office (privacy officer) | Imagery and signals analysts, data engineers and stewards, IT Operations staff, Security Team | Phase 1 |
| Counterfeit and Tamper Recognition at Receipt | Program Office (supply chain lead) | Platform administrators, OT maintainers and vendor support | Phase 1 |
| Operating and Maintaining KESTREL's Aircraft and Stations | Fleet Operations | UAS operators, OT maintainers and vendor support | Phase 1 |

**Qualification.** Privileged administrators and Security Team members also meet DoDM 8140.03 qualification for their work roles before the role is authorized. The ISSM confirms each person's qualification in the Access Request. A person who is not yet qualified is not given the role. Privileged administrator positions are coded to DCWF work roles 451 and 441, and Security Team positions to 511 and 531. Each completion record for those curricula carries the person's work role code and the date the ISSM confirmed the qualification.

**Roles with no curriculum.** Program Office staff hold no technical access beyond shared reports and the service desk, so the baseline suffices. Partners, CSSP analysts, and penetration testers are trained by their own organizations, as the Purpose and Scope section states.

**Content from other plans.** The Incident Response Plan's responder training and the privacy charter's role-based privacy training are delivered as curricula here, so one record tracks them. The responsible AI policy in the AI/ML Governance Charter's Section 3 is taught the same way. Secure Development and Building and Operating KESTREL's Models and Data teach its commitments and the tests a design must pass. Operating and Maintaining KESTREL's Aircraft and Stations teaches its bar on any model commanding an aircraft, and the operator's approval of every agent draft.

---

## 3. Training Completion Tracking and Enforcement

*Traces to GV-2.3.4.*

Completion is tracked against the access roster, not the learning platform's roster. The roster is every account in Active Directory that carries a DoD ID number, outside the Disabled OU. Reconciling from that side finds people who never enrolled in a course at all.

**Recording a completion.** A person submits each DoD course's completion certificate through the Training Completion request type in Jira Service Management. IT Operations verifies the certificate against the issuing site before resolving the request, and the resolution records the completion date. The instructor of each KESTREL briefing or curriculum records its completions in the same request type.

**The daily run.** Ansible Automation Platform runs the enforcement play each morning. It reads the roster and the verified records, and the training decider applies four rules.

1. A course falling due in 30 days or 7 days sends the person a reminder. The service desk mails it through the parent organization's or performer's enterprise email relay.
2. A course past its due date suspends the account the next day, with no grace period. The account is disabled and stamped with the training hold.
3. A held account whose courses are current again is enabled. Only an account carrying the training hold stamp is restored this way, so a departed or suspended-for-cause account never returns through it.
4. An anchored account with no training record at all is reported to IT Operations.

A Tier 0 account is never disabled by the play. Its lapse opens a Tier 0 task instead, since only the Tier 0 administrators disable Tier 0 accounts.

**The gates.** Enrollment enables an account only once both DoD courses are current, and the enrollment playbook runs the same decider to check. An Access Request is provisioned only once the briefing and the bundle's curricula are current, which the request's Training complete field records.

**Retention.** Completion records are kept as long as the access requests they gate: 6 years after the account is terminated, under the DMP's row 18.

**Station accounts.** Ground control station accounts follow their directory account at the station's next sync, so a suspension reaches the stations without a separate step.

---

## 4. Simulated Social Engineering Exercise

*Traces to GV-2.3.2.*

KESTREL tests what the baseline teaches twice a year, in two kinds of round. KESTREL runs no enterprise email of its own, so the phishing rounds are inherited, while the pretext test is KESTREL's own.

| Round | Run by | Reaches | Results |
|---|---|---|---|
| Phishing | The parent organization's enterprise email | Government staff | Per person, by DoD ID number: reported, no action, clicked, or submitted |
| Phishing | The performer's enterprise email | Performer staff | The same |
| Pretext | The Security Team (ISSM) | IT Operations staff at the service desk | Per person: refused and reported, refused, or complied |

**The pretext test.** A Security Team member, by phone or through a service desk request, poses as an administrator who has lost a card. The caller asks for an account reset, an enrollment change, or a group change without the verification that Service Desk Identity Verification teaches. The service desk lead and the ISSM know the round's window, and no one else does. A request the agent completes is reversed at once, and the round's records name each change made.

**Who is not tested.** CSSP analysts and penetration testers are tested by their own organizations under their agreements, and partners by their own nation. Vendor engineers hold one support case's access for at most 30 days, so no round reaches them.

**Follow-up.** The Security Team enters each round's results, and the [follow-up decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/exercise_followup.py) applies three rules.

1. A person who clicked, submitted, or complied takes Recognizing and Reporting Social Engineering at KESTREL within 14 days. It is recorded through the Training Completion request type like any other course.
2. A person who fails two rounds in a row goes to their team lead and the ISSM, who decide what more the person needs.
3. A team whose failure rate passes 10 percent, with at least five people tested, gets a briefing from the Security Team within 30 days.

A missed refresher goes to the person's team lead and the ISSM rather than suspending the account, since the baseline courses that gate access are still current. The ISSM also reads each round's results when refreshing the KESTREL Security Reporting Briefing, so a lure that worked shapes the next year's content.

---

## Approval

**Approved By:** ISSM Marcus Oyelaran approved version 1.0, as the procedure tier's approver, recorded in decision [CCB-2027-119](Configuration-Control-Board-Decision-Log) (Notional). The ISSM approved version 1.1 in [CCB-2027-137](Configuration-Control-Board-Decision-Log).

**Circulated To:** every team lead, IT Operations, the Security Team, the privacy officer, the supply chain lead, and the PSO.

**Approval Date:** 2028-06-30, and 2028-09-11 for version 1.1.

**Stored In:** KESTREL's Confluence, in the governance space. The page's version history is the record of each revision.

**Modification Rights:** Only the Security Team edits the page. A revision takes effect once the ISSM approves it and its version history row is added.

---

## Periodic Review and Revision

**Review Cadence:** Annually, with the system security policy.

**Revision Triggers:**
- A new entitlement bundle or privileged tier, which needs a curriculum or a stated reason for none
- A change to DoD's baseline courses or their cycle
- An incident a user could have recognized and reported sooner
- A product substitution recorded in the Security Implementation Plan, for any product this document names
