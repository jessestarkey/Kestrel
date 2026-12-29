> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Incident Response Plan.

# KESTREL Incident Response Plan (IRP)

This plan governs how KESTREL responds to an adversary, from declaring an incident through containment, reporting, and the review that follows. It is the platform-independent policy layer above KESTREL's runbooks, which hold the step-by-step actions. It carries out the design decisions in the [Response section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/09-response.md) and names the products that enforce them. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/09-response.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** IR-1 (partial) and IR-8 (full), held through RS-4.1.

> **Interim IRP in Phase 1.** The interim authorization to test runs from the first build, so part of this plan takes effect early. Sections 1, 2, 3, 6, and 8 form the interim IRP, approved in Phase 1. They cover declaring an incident, reporting it, and who acts. Sections 4, 5, and 7 and the runbooks take effect when the full IRP is approved in Phase 2. The fleet rules in Section 5 apply from Phase 3, when the fleet integrates.
>
> Until the full IRP is approved, containment is manual. The owning team acts at the ISSM's direction, and the CSSP's containment playbooks start in Phase 2. Responders preserve an affected host and its logs and reimage nothing without the ISSM's approval.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| IRP Version | 1.16 |
| Date | 2030-08-31 |
| Prepared By | KESTREL ISSM, with Fleet Operations, the ML Team, the CSSP, the PSO, and program counsel |
| Approved By | Configuration Control Board, chaired by the chief engineer, for the interim IRP |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.28 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-24 | KESTREL ISSM | Initial draft, marking the sections that form the interim IRP for Phase 1 |
| 0.2 | 2028-01-10 | KESTREL ISSM | Replaced the criticality tiers with the four mission criticality ratings, which count a wrong output as well as an outage, in the asset table, the severity table, and the anomaly rule |
| 1.0 | 2028-02-03 | KESTREL ISSM | Approved Sections 1, 2, 3, 6, and 8 as the interim IRP. Added the plan's handling, linked the AO incident report template, and stated the CSSP's interim access in Section 8 |
| 1.1 | 2028-06-03 | KESTREL ISSM | Recorded the CSSP annex in Section 8, with an incident declaration row in the division table, the telemetry feed and its stall alert, and the reporting and directive terms. Gave a stalled feed to the Logging Administrators, as DE-3.3.2 requires |
| 1.2 | 2028-06-30 | KESTREL ISSM | Replaced the CSSP's interim access in Section 8 with its own VDI pool and its rule to the monitoring platform |
| 1.3 | 2028-07-18 | KESTREL ISSM | Added ending remote desktop sessions during an incident to Section 5 |
| 1.4 | 2028-08-24 | KESTREL ISSM | Added data service threat findings to Section 2 |
| 1.5 | 2028-09-11 | KESTREL ISSM | Recorded the first annual review. Added business impact ratings, the lost aircraft type, and the response runbooks to Section 2, and CSSP advisories and assistance to Section 8 |
| 1.6 | 2028-09-29 | KESTREL ISSM | Added provider security contacts to Section 3, the actions taken before an analyst reads a finding to Section 5, and exercises and the improvement register to Section 7 |
| 1.7 | 2028-10-18 | KESTREL ISSM | Rewrote declaring an incident and added investigating an incident to Section 2, and added the asset containment dispositions to Section 5 |
| 1.8 | 2028-11-06 | KESTREL ISSM | Added production host isolation with Defender XDR and endpoint response by device group to Section 5 |
| 1.9 | 2028-11-24 | KESTREL ISSM | Rewrote evidence handling and forensics in Section 4, and added fleet containment with its approval routing and runbook to Section 5 |
| 1.10 | 2028-12-13 | KESTREL ISSM | Added the response team register to Section 1, severity and paging to Section 2, reporting and disclosure to Section 3, the SOAR playbooks to Section 5, and the spillage register to Section 6 |
| 1.11 | 2028-12-31 | KESTREL ISSM | Added account containment, eradication, and the return to service to Section 5 |
| 1.12 | 2029-02-17 | KESTREL ISSM | Added the criticality feed to Section 2, automated evidence collection to Section 4, and network isolation to Section 5 |
| 1.13 | 2029-04-05 | KESTREL ISSM | Added insider threat cases to Section 2, sharing during an active incident to Section 3, and the functional exercise to Section 7 |
| 1.14 | 2029-06-22 | KESTREL ISSM | Added the review of patterns across incidents and exercises to Section 7 |
| 1.15 | 2029-10-22 | KESTREL ISSM | Added deception triggers and the drafted incident timeline to Section 2, and the response metrics dashboard to Section 7 |
| 1.15.1 | 2030-07-28 | KESTREL ISSM | Restated the Approval section with the board decision for each version through 1.15, answering IA-2030-01-05, under CCB-2027-208. No other text changed. The annual review of 2030-01-30 read version 1.15 |
| 1.16 | 2030-08-31 | KESTREL ISSM | Added triaging a finding to Section 2: the queue's owner and hours, the time allowed at each severity, and the dispositions an analyst closes a finding with, which SABER 2.0 added as DE-3.1.7 (CCB-2027-217) |

**Handling.** This plan would help an adversary who obtained it, since it names who acts, how fast, and through which channels. A live copy is marked CUI, and this copy is notional and unclassified. The live copy is kept in a restricted space in KESTREL's Confluence, readable only by the circulation list under Approval and editable only by the ISSM and the ISSOs. Printed copies are not made. Confluence's audit log records every view and change, and a copy exported for the CSSP travels only over the encrypted channel in its service agreement.

---

## Purpose and Scope

This IRP covers every component inside KESTREL's authorization boundary. That includes the IL5 cloud, the mission data center, the alternate site, the UAS fleet, and KESTREL's AI models and agents. It also covers a performer laptop holding KESTREL source code, though the performer handles that laptop's own response. It does not cover the IL6 enclave, which has its own plan, beyond the spill reporting in Section 6. Restoring the mission after an incident belongs to the Contingency Plan. The yearly functional exercise rehearses the handoff between the two plans.

---

## 1. Team Structure, Authorities, and Resourcing

*Traces to RS-1.2.1, RS-1.2.3, and RS-1.2.4.*

| Role | Who holds it | Authority |
|---|---|---|
| Incident lead | The ISSM, or an ISSO the ISSM names | Declares and closes incidents, sets severity, directs containment and eradication, and makes every report to the AO |
| Investigators | The ISSOs and security analysts | Investigate in Splunk Enterprise Security, collect evidence, and run approved playbooks |
| Around-the-clock containment | The CSSP | Runs the pre-approved containment playbooks when an incident cannot wait for the Security Team, and holds no administrative role |
| System owners | The Platform Team, IT Operations, the Data Team, and Fleet Operations | Carry out containment and eradication on their own systems at the incident lead's direction |
| Model owner | The ML Team | Accountable for any model implicated in an incident, including withdrawing a model version |
| Use case owner | The team that sponsors the use case | Decides whether a use case keeps running, including the mission-planning agent and the coding agent |
| Flight authority | Fleet Operations' operations lead, or the shift lead at the operating site | Approves any action that touches a station, launch equipment, or a datalink, under Section 5 |
| Shutdown authority | The program manager | Approves taking a mission service offline, on the incident lead's recommendation |

The [response team register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/team.yaml) (`infra/response/team.yaml`) holds these roles, the responders who fill them, and the rest of this section as data. A check holds it to this table, the appointment register, the training register, and the paging routes in Section 2.

**On-call coverage.** One security analyst is on call at all times on a weekly rotation among the four analysts. The paging service reaches the analyst, under Section 2's paging routes. The three ISSOs stand a weekly backup rotation, and the ISSM is the next step. The CSSP monitors around the clock, so it covers the minutes before the on-call analyst responds. Each facility has at least its minimum number of responders who can be admitted to it. That minimum is two at the alternate site and at each operating site, where Fleet Operations also acts under Section 5.

**Escalation.** An unacknowledged page goes from the on-call analyst to the on-call ISSO, then to the ISSM. The ISSM brings in the program manager when a mission service may go offline, or when a severity 1 page stays unanswered for two windows. A severity 1 or 2 incident also pages the ISSM and the affected team's lead. An AI incident of severity 1 or 2 goes to the AI/ML Governance Review Board within 1 business day. The board decides whether the use case keeps running and whether its certification stands. An AI incident carries no reporting duty beyond Section 3. However, it triggers the privacy office's obligation when it exposes personal information, the partner obligation when it reaches a partner, and the vendor obligation when the foundation model provider reports a compromise.

**Training.** Every responder takes the training module for their role before joining a rotation, then again each year. There are four modules: leading an incident, triage and investigation on call, AI incidents, and fleet incidents. Each runs as a simulated incident in the exercise environment, which is the Platform Dev/Test spoke and the non-production device group. Exercise pages reach the trainee alone, never a live rotation. The modules are delivered through the Security Roles at KESTREL curriculum, so a lapse suspends the person's access under the training procedures. Each module records the runbooks it uses, and a check fails a module older than any of them, so a revised runbook revises its training.

**Resourcing.** The Security Team staffs three ISSOs and four security analysts, enough for the on-call rotation and its backup. The program manager funds the CSSP agreement, Splunk Enterprise Security, Splunk SOAR, Jira Service Management, and the paging service through the program budget. The program manager's endorsement of this staffing is a standing commitment, reviewed with this plan each year. A departure that takes the staffing below these numbers revises this plan.

---

## 2. Incident Classification, Severity, and Escalation Triggers

*Traces to RS-1.5.1, RS-1.5.2, RS-2.2.4, RS-2.4.1, RS-2.4.2, RS-2.5.1 to RS-2.5.3, DE-1.5.3, DE-1.7.3, and DA-1.4.3.*

**Asset mission criticality.** *Traces to RS-2.4.1.* Each asset carries a mission-criticality tag in Jira Service Management Assets, set from the business impact analysis. The rating is the worse of what the asset's loss and a wrong or compromised output would do. The [business impact classification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/criticality.yaml) (`infra/inventory/criticality.yaml`) rates every system in the backup coverage baseline and every data store in the data catalog, and names the team accountable for each rating. Applications and models carry their ratings on their own records.

| Mission criticality | What it covers today | Mission consequence | Response commitment |
|---|---|---|---|
| Mission-critical | The command link, the ground control stations and the ground segment's configuration, the identity provider and DNS, the HSMs and PKI, the privileged access platform, the hubs' rule base, the pipeline's signing, registry, and vulnerability monitoring path, and the onboard detection and mission-planning AI | Its loss halts signing or release, or a wrong output can affect a flight | Contain within 1 hour of declaration |
| Mission-essential | The documentation and service desk platforms, the data lake, the backup repository and its key manager, the data center fabric, the mission teams' applications, and the AI that produces mission products | Its loss stops a mission function until restored, or a wrong output corrupts a mission product or partner release | Contain within 4 hours |
| Mission-support | The security monitoring platform, the evidence store, the scanners, the automation and configuration management platforms, the training platform, and the coding agent | Its loss degrades work that has a workaround, or a wrong output affects only the program's own work | Contain within 1 business day |
| Administrative | Dev/test, training scratch, experimentation, and the alert triage assistant | Neither its loss nor a wrong output affects a mission function | Contain within 1 business day |

**Keeping the ratings honest.** A rating has two limits. First, no system sits below its floor from the business impact analysis. A process that cannot run without a system lifts it to that process's rating, and one that relies on it less directly lifts it to at least mission-support. That floor keeps indirect assets, such as the directory, DNS, the PKI, and the log pipeline, from being under-rated. Second, no more than 10 systems are mission-critical, so the top level still means respond first. A rating above its floor records why, and a check enforces both limits. Each owning team reviews its ratings each year with the Contingency Plan's owner, and the ISSM approves the register.

The threat models and the VPMP use the same ratings. The Contingency Plan uses recovery objectives instead, which come from outages alone.

**Insider threat cases.** *Traces to DE-1.6.3.* An insider threat case is not an incident until the PSO says it is. The nightly correlation report opens a case for a person whose behavior score reaches the review tier alongside a second indicator class, such as a DLP decision, a compromise finding, or a badge mismatch. The Security Team lead triages each case within one business day and refers it through the restricted Insider Threat Referral request, which carries no record content. The PSO convenes the insider threat hub with program counsel, the privacy officer, and the ISSM, and decides the case under its own authority. A case the PSO hands back as a security incident is declared here by the ISSM and run under this plan, with the PSO's case kept apart from the incident record (see the [behavior register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/behavior.yaml)).

**From rating to severity.** *Traces to RS-2.4.2.* The rating reaches each incident as a field, not as a note in the record's body. The hourly inventory sync writes each asset's rating into Enterprise Security's asset lookup as its priority, so every finding on the asset carries its urgency. Enrichment copies the tag from Assets onto the incident record, and the severity model takes it as the input that sets a confirmed compromise's floor. An asset with no rating is treated as mission-essential in all three places, never as the lowest level, so a system missing from the inventory is still escalated. The [criticality feed check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_criticality_feed.py) fails if a level loses its priority or floor, if the order between levels breaks, or if the three defaults disagree.

**Severity.** *Traces to RS-2.5.1.* Severity is computed from four inputs. They are what happened to the asset, given its mission criticality, the sensitivity of the data at risk, the incident's scope, and whether it can affect an aircraft. Each input sets a floor, and the most severe floor wins. An incident reaching more than one owning team's systems, or the identity provider, is at least severity 2. The [severity model](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.yaml) (`infra/response/severity.yaml`) holds the floors, and [`severity.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.py) computes the result. The Splunk SOAR step that declares an incident runs it, so every record is scored the same way on every shift. The record keeps each input and floor, so anyone can see how its severity was reached. A check scores each statement in the table below and fails if the model disagrees with it.

| Severity | Any of these | Acknowledge within | Paging route |
|---|---|---|---|
| 1 | Can affect an airborne aircraft or flight control. Confirmed compromise of a mission-critical asset. Confirmed loss of partner data or personal information. | 15 minutes | On-call analyst, ISSO, ISSM, and the affected team's lead, at any hour |
| 2 | Confirmed compromise of a mission-essential asset. Confirmed exposure of CUI inside the boundary. An AI agent acting outside its approved scope. A touch of any decoy or canary credential. | 30 minutes | On-call analyst, ISSM, and the affected team's lead, at any hour |
| 3 | Confirmed compromise confined to mission-support or administrative assets. A malicious event blocked before it took effect. | 4 hours | On-call analyst, in business hours |
| 4 | A policy violation with no compromise | Next business day | Security Team queue |

A detection the analyst cannot yet confirm is scored one level lower until it is confirmed. Any responder may raise a severity. Only the incident lead may lower one, and the reason is recorded on the incident record.

**Paging.** *Traces to RS-1.5.1, RS-1.5.2, and RS-2.5.3.* Each severity selects its paging route with no one deciding each time. The [notification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/notification.yaml) (`infra/response/notification.yaml`) holds each route, its channels, and its escalation, and the paging service is configured from it. Splunk SOAR pages from the data center over F29, the only path the rule base admits to the paging service. A page reaches each person by push and text message, then by voice call after half its window. An unacknowledged page is sent again and escalates to the next step on its own. A severity 1 page escalates to the program manager after 15 minutes, and a severity 2 page to the ISSO rotation after 30. After two windows the CSSP's watch officer calls the on-call analyst on the secure phone. A page carries only the incident ID and severity, which [`page.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/page.py) enforces.

No incident moves by mail. Splunk SOAR opens the record through Jira Service Management's API, and mail intake on the Security Incidents queue is off. When the service desk cannot open the record, or the circuits to the cloud are down, SOAR pages at once under its own container ID. The record takes that ID when the service desk returns. Splunk raises a finding when a handoff to the service desk fails, or when a page cannot reach the paging service.

**AI incident types.**

| Incident type | Example | Usual severity |
|---|---|---|
| Training data poisoning | A tampered training snapshot reaches a model in training | 2, or 1 if the model is fielded |
| Prompt injection | Instructions hidden in a retrieved report steer a model's output | 2 |
| Jailbreak abuse | A user makes the foundation model ignore its system prompt | 3, or 2 if data leaves the user's need to know |
| Model theft | Model weights leave the registry or a serving endpoint | 1 for an onboard model, 2 otherwise |
| Personal information in model output | A model returns personal information the user may not see | 1 |
| Concept drift by an adversary | A detection model's accuracy falls as an adversary changes signatures | 2 |
| AI agent misuse | An agent calls tools outside its approved scope, bypasses an approval, or chains tool calls it was not granted | 2, or 1 if it touches a flight |
| Tampered or misbehaving edge model | An onboard model fails its hash check or behaves outside its certified envelope | 1 |
| Foundation model compromise | The provider reports a compromise of the deployment KESTREL uses | 2 |
| Lost aircraft | An aircraft is lost with its onboard model and datalink module, which are treated as exposed | 1 |

*Traces to RS-2.5.2.* Each type has its runbook in the [Incident Response Runbooks](Incident-Response-Runbooks), and a check fails if a type here has none. The severity model records each type's runbook, the outcomes that detect it, and the conditions that raise its severity. The Security Incidents queue's AI incident type field lists these types and no others, so an AI-flagged record is classified the same way on every shift.

**Declaring an incident.** *Traces to RS-2.1.1 to RS-2.1.3.* The Splunk SOAR triage playbook that enriches a finding also opens its incident record in Jira Service Management's Security Incidents queue. It does so when the finding meets any of the criteria below, and otherwise opens a triage request. The [automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml) (`infra/splunk/automation.yaml`) holds the criteria, the fields, and their sources.

- The finding is critical, or high on a mission-critical or mission-essential asset.
- Findings from two or more detections name one entity inside the first finding's suppression window.
- The finding names a technique in a CSSP advisory issued in the last 30 days.
- A Defender for Cloud finding selects a runbook.
- A network or OT anomaly meets an adjudication rule below.
- The finding comes from a decoy or canary credential, under the deception rules below.

**Triaging a finding.** *Traces to DE-3.1.7.* The Security Team owns the triage queue in Jira Service Management. The on-call analyst rotation covers it at every hour for findings that could be severity 1 or 2, and in business hours for the rest. An analyst triages each finding within the acknowledge time its severity sets in the table above. The analyst closes it with one of four dispositions:

- **Incident:** it meets a criterion above, or the analyst confirms a compromise, so it becomes an incident record.
- **Explained:** the activity is real but has a business reason, which the analyst records.
- **False positive:** the detection fired on activity it should not match, so the Security Team tunes it.
- **Duplicate:** an open incident or triage request already covers it, which the analyst links.

The record opens with the source findings, their entities, and the discovered time, which is the earliest finding's time and starts the reporting clocks. Enrichment adds the asset's owner, team, mission criticality, and containment disposition from Assets, along with the data classification, network segment, identity record, prior incidents from the last 180 days, and recent changes. An asset with no owner opens an inventory defect in the Platform Team's Assets queue rather than leaving the field blank. The on-call analyst confirms and declares the incident, or closes the record with a reason.

The incident record is the master for state, owner, and closure. The ES notable, the SOAR container, the Defender for Cloud finding, and the Defender XDR incident carry its key and follow it in both directions. A platform that closes its copy first is noted on the record, which stays open. The enclave's analyst copies state across by hand at each shift handover, since no connection crosses that boundary.

**Investigating an incident.** *Traces to RS-2.2.1 to RS-2.2.3.* Findings that name one entity inside their severity's suppression window join one record, and a repeat of one detection raises the record's count rather than opening another. A Defender XDR or Defender for Cloud incident with matching entities joins the open record as well. Only the incident lead splits a record. Responders investigate from the KESTREL Investigation Workbench in Splunk Enterprise Security, which shows an entity's records from every index on one UTC clock and what it reached. Each runbook names the [query sets](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/investigation.yaml) it opens first, and each query also runs from the search bar as a macro. A result set that a finding or decision rests on is exported with its search text and job ID to the incident's folder in the evidence store. Its SHA-256 hash goes on the record under Section 4. Where the default logging cannot answer a question, the incident lead asks the component's owner to raise it, which the owner does within 60 minutes. The owner returns it to baseline at closure, and a record with a raise still open cannot close. A raise on a fleet or ground segment system goes to the vendor through Fleet Operations, who must concur.

**Drafting the timeline.** *Traces to RS-2.2.4.* Once an incident's first result sets are preserved, the incident lead may have the alert triage assistant draft its timeline. The assistant reads only the preserved rows and the record's entities, through the AI gateway, under the [incident timeline prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/incident-timeline.md). Each entry must quote the row it came from and give the time that row records, or [`timeline.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/timeline.py) marks it unverified. An unverified entry is a lead to check, never a finding. The incident lead confirms or sets aside each entry within 7 days, and only a confirmed entry reaches the record's timeline. Each draft and decision is filed in [`timelines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/timelines.yaml). When the assistant is unavailable, the analyst builds the timeline from the workbench, as before.

**Network and OT anomalies.** *Traces to DE-1.7.3.* The CSSP triages a network or OT anomaly first, within 30 minutes, and calls its adjudicator. Platform Team network engineers adjudicate IT anomalies, and Fleet Operations' OT maintainers adjudicate ground segment ones, since only they know whether a conversation had an operational reason. The adjudicator saves the Corelight, firewall, or Guardian capture to the triage request at triage, before the sensor buffer rolls, not at escalation. The [anomaly triage record](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/anomaly-triage.yaml) (`infra/response/anomaly-triage.yaml`) names the detections, the adjudicators, and each capture with how long its sensor holds it. An anomaly becomes an incident when any of these holds:

- The adjudicator confirms it as malicious.
- It stays unexplained four hours after triage on a mission-critical asset, or one business day on any other.
- It touches a command and control path to an aircraft.

**Data service threat findings.** *Traces to DA-1.4.3.* The CSSP triages each finding a data service detection raises, and the store's data owner joins the investigation. The [data service threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/threat-detection.yaml) names the owner of every store, since only the owner can say whether an account had a business reason to read the data. Before a finding is closed, the triage analyst collects four items into its record:

1. The finding and its drilldown records, exported to the evidence store at triage, before the platform's own logs age out.
2. The identity's sign-in records, and its role and bucket policy grants at the time.
3. The store's audit records for the identity across the finding's window and the 7 days before it.
4. The data owner's statement of whether the access had a business reason.

A finding closes as explained, as a false positive, or as an incident. It becomes an incident when any of these holds:

- The data owner finds no business reason for the access.
- Data left a zone outside its named release paths.
- A request crossed the payload vendor split, and the bucket policy admitted it.
- The identity's credentials are suspected stolen.

A false positive goes back to the Security Team, who tune the detection or its threshold in the DMP.

**Deception triggers.** *Traces to DE-1.5.3.* Decoy hosts, decoy datasets, and canary credentials have no legitimate user, so a touch of any of them has no benign explanation. The [deception register](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/deception.yaml) names each one and the detection that raises it. Every deception finding is critical, and the triage playbook declares its incident at once, without a triage request. The severity model treats a trigger as confirmed and gives it a floor of severity 2, so it pages the on-call analyst, the ISSM, and the owning team's lead at any hour. The finding names the decoy or canary touched. The analyst exports the Deception Center's session record for a decoy to the incident's folder in the evidence store, under Section 4. A trigger is never scored by confidence, joined to a correlation first, or left to age in a queue. The finding still enters the correlation searches, so later findings on the same source join its record.

---

## 3. Reporting, Notification, and External Communications

*Traces to RS-1.4.1, RS-1.4.2, RS-1.6.1 to RS-1.6.3, and RS-1.6.4.*

| Obligation | Trigger | Deadline from discovery | Who reports | How |
|---|---|---|---|---|
| CSSP | Every declared incident | At declaration, automatically | Jira Service Management | Notification to the CSSP's operations center |
| DoD reporting chain | Every reportable event under CJCSM 6510.01B | The timeline CJCSM 6510.01B sets for its category | The CSSP | The CSSP's own reporting channel |
| AO | Severity 1 or 2 | 1 hour for severity 1, 4 hours for severity 2 | The ISSM | Phone, then the [AO incident report](AO-Incident-Report-Template) |
| AO | Severity 3 or 4 | The monthly continuous monitoring report | The ISSM | The monthly report |
| Partner nations | Partner data affected | 24 hours after the AO is told | The foreign disclosure officer | The channel each memorandum of agreement names |
| DoD component privacy office | Personal information breached | The timelines DoD privacy policy sets, with the privacy officer told within 1 hour | The privacy officer | The component's breach report |
| DC3 | A performer laptop holding KESTREL source code is involved | 72 hours, under DFARS 252.204-7012 | The performer | The DIBNet portal |
| Vendor | The incident involves a vendor's product | When the incident lead decides the vendor is needed | The ISSM | The vendor's support agreement |

Each deadline runs from the incident's discovered time, which the record carries from the moment it opens, never from declaration or containment. The [reporting register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml) (`infra/response/reporting.yaml`) holds each row with its authority, approver, template, and channel, and a check holds it to this table. [`reporting.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.py) lists the reports an incident owes and when each is due. The incident lead runs it at declaration and whenever the severity or scope changes.

**What may be disclosed.** The PSO and program counsel decided these rules in advance, so nobody decides them under a deadline. A vendor learns only what it needs to fix its product, namely the product and version, the indicators that touch it, and the behavior seen. It never learns CUI about KESTREL's missions or anything about other vendors' products. A partner nation learns what its agreement allows, cleared by the foreign disclosure officer for each notice. Nothing classified is disclosed through any KESTREL channel.

**Working with a vendor.** *Traces to RS-1.6.3.* When a vendor's product was the entry vector or is otherwise involved, the ISSM opens a vendor coordination record linked to the incident record. The ISSM and the vendor agree the joint investigation's scope, exchange indicators through the vendor's support agreement, and agree a dated eradication or patch commitment. The record closes when Exploited-Vulnerability Closure Verification confirms the fix, and the vendor's conduct becomes a finding in the supplier register. A vendor that misses its date goes to the contracting officer and the program manager, and the incident lead decides interim containment.

**Who speaks for the program.** Only the program manager speaks for KESTREL outside the reporting chain. The program office's public affairs officer reviews each statement first. No responder speaks to the press or posts about an incident.

**Provider security contacts.** *Traces to RS-1.4.1 and RS-1.4.2.* Every security contact KESTREL keeps with an outside provider is a monitored role address, never a person's mailbox. A provider's notice then still lands when someone is away. The [contact register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/contacts.yaml) lists each one, including Defender for Cloud's contact on the hub and every spoke subscription, which the landing zone code sets to the Security Team's address and the CSSP's operations center. Subscription owners are not mailed, since they are named people. The other contacts sit in the Entra ID tenant, the Azure support agreement, and the vendors' advisory portals. The ISSM reviews them each quarter and whenever the Security Team's rotation changes. Each review sends a test message to every address and records who answered, and a contact that reaches nobody is fixed that day.

**Sharing during an active incident.** *Traces to RS-1.6.4.* While an incident is open, the response team shares its technical context with outside correlation partners to learn whether the activity is part of a broader campaign. The incident lead proposes a share when the incident is severity 1 or 2, when an indicator came from outside the boundary, when the CSSP asks, or when a partner's systems may be involved. The ISSM's release determination is recorded on the incident record before anything leaves, and the PSO joins for anything beyond indicators and technique identifiers. A share carries only indicators, ATT&CK and ATLAS technique identifiers, the affected product and version, the times seen, and the severity, as STIX 2.1 marked CUI. It never carries host or account names, mission details, partner data, personal information, or anything classified.

The CSSP is the main partner, over the assistance request on F11 and STIX sightings over TAXII on F31, and it reports whether its other customers see the same activity. DoD intelligence producers answer only through the CSSP or the cleared government point of contact. When a performer laptop is involved, the performer's security office exchanges with DC3's DIB Cybersecurity program and passes DC3's analysis back. Partner nations exchange through the foreign disclosure officer under their agreements, and the privacy office receives a breach's scope but no indicators. Every indicator that comes back enters the threat intelligence program's vetting queue. KESTREL joins no ISAC until Inter-Org/ISAC Indicator Sharing Participation decides membership. The [reporting register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml) holds each partner's channel and terms, and every exchange is logged on the incident record.

---

## 4. Evidence Handling and Legal and Compliance Requirements

*Traces to RS-2.3.1 to RS-2.3.4.*

**Collection.** *Traces to RS-2.3.1.* Evidence is collected at declaration and before any containment step, so memory and running state are taken before isolation changes them. The [collection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/collection.yaml) sets each host class's captures in volatility order: memory, then processes and connections, then Defender's investigation package, then disk snapshots, then logs. A Splunk SOAR playbook runs them through Defender XDR live response with its own collection identity, which cannot isolate a host. Every isolation playbook runs the same collection step first, and a check fails any playbook that contains a host before collecting from it. Each capture is hashed as it is written to the evidence store. The Tier 0 administrators collect from Tier 0 hosts without a memory image, since those hold key material. Fleet Operations collects from fleet equipment by the manufacturer's procedure, in a maintenance window or after landing, with the operations lead's concurrence. Captures never include key material, and datalink crypto modules and HSMs are never imaged. A capture that may hold spilled classified information never enters the evidence store, and goes to the spillage response in Section 6 instead.

**The evidence store.** *Traces to RS-2.3.3.* Evidence goes to one NetApp StorageGRID bucket under S3 Object Lock in compliance mode, which no one can shorten or lift, the grid's root account included. Its endpoint sits in its own data center segment, which only the security monitoring segment reaches. The bucket is kept out of backup and replication, so each capture exists once, under its lock and its access rules. Only the Security Team holds a grant, and no administrator of a source system can read or remove evidence. The [evidence store register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/evidence-store.yaml) sets the bucket, its grants, and the rules below, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_evidence.py) holds them to this section.

| Principal | May do |
|---|---|
| The forensic responders, named Security Team staff | Add captures and custody entries, and read originals to make working copies |
| Splunk SOAR's evidence writer | Add captures and custody entries, and read nothing back |
| The forensic workstation | Read working copies, and write its findings |
| The evidence custodian, the ISSM | Extend locks at closure, and place and lift legal holds |

**Hashing.** Each capture is hashed with SHA-384 as it is written. The hash goes into the capture's first custody entry and onto the object as metadata. Before each working copy, before any release, at closure, and each year, a responder rehashes the capture and compares the three values.

**Examination.** *Traces to RS-2.3.2.* Analysts examine working copies, never originals, on the forensic workstation. It sits in the evidence store's segment, which reaches no other segment, and it takes no inbound connection. Recovered malware runs only in a guest on the workstation with no network adapter. The toolchain is The Sleuth Kit with Autopsy, Volatility 3, Plaso, YARA, and ClamAV, as the [forensic toolchain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/forensics.yaml) lists. Each finding is written back under its incident's prefix and added to the incident record with its hash, so the analysis stays with its incident.

**Retention.** Program counsel, the PSO, and the government AO set these periods. Each capture is locked for three years when it is written, the longest fixed period below. At closure, the evidence custodian extends each lock to the closure date plus its class's period.

| Evidence | Kept for |
|---|---|
| Captures from a severity 1 or 2 incident | 3 years after the incident closes |
| Captures from a severity 3 or 4 incident | 1 year after the incident closes |
| Captures from an incident reported to DC3 | At least 90 days after the report, and 3 years after closure |
| The incident record and chain of custody log | For the life of the system |

**Legal hold.** Program counsel, the PSO, or the government AO may place a hold on any evidence, and the evidence custodian applies it as an S3 legal hold. Any of these triggers a hold:

- Litigation is pending or reasonably anticipated
- A criminal, counterintelligence, or personnel investigation names the incident
- DC3, the CSSP, or law enforcement asks that the evidence be kept
- A safety investigation involves an aircraft or ground equipment

A hold stops deletion until program counsel, with the government AO's concurrence, releases it. The custodian records each hold and release in the custody record and on the incident record.

**Chain of custody.** Each item keeps its own custody record, one entry per event, under the evidence store's custody prefix. An entry records collection, access, copying, transfer, a hold or its release, release outside the Security Team, or disposal. Each entry captures the following:

- The item, its incident, and the event.
- The authenticated identity that acted, and when.
- Where the item is, and its SHA-384 at collection.
- The reason for every event after collection.

Each entry carries the hash of the entry before it, so an edited, removed, or reordered entry breaks the chain. StorageGRID's audit log records who wrote each entry, and Splunk raises any refused request or deletion attempt on the store.

**Release.** Evidence leaves the Security Team only as a release event in its custody record. A release is a classification and releasability determination made with the PSO, and program counsel approves it.

---

## 5. Containment Authorities

*Traces to DI-5.5.3 to DI-5.5.5, NE-2.7.8, RS-3.1.1 to RS-3.1.3, RS-3.2.1, RS-3.2.2, RS-3.3.1 to RS-3.3.3, RS-3.4.1 to RS-3.4.3, RS-3.6.1, and RS-3.6.2.*

**Before an analyst reads a finding.** *Traces to DE-3.1.4.* Every finding Splunk Enterprise Security raises goes to Splunk SOAR. The triage playbook for the finding's severity may enrich, tag, open a triage request, join a repeat to the first finding, and page the on-call analyst. Those actions change no system, so they run under the first row below. The [automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml) lists them, and a check holds every detection to it. Fleet and ground segment findings take no automated action at all.

**Automated actions.** Splunk SOAR runs each containment playbook and updates the incident record at each step. Its service identity can take only the actions below. It cannot change policy beyond quarantine or touch break-glass accounts, Tier 0, or fleet systems.

| Action | Disruption | How it runs |
|---|---|---|
| Enrich an alert, open a ticket, or send a notification | None | Unattended |
| Collect evidence from a host before containment | None | Unattended |
| Isolate a host outside production with Defender XDR | Low | Unattended |
| Isolate a production host with Defender XDR | High | Security Team approval in the playbook |
| Move a cloud workload into a Panorama quarantine policy | High | Security Team approval in the playbook |
| Move a data center host into an ACI quarantine endpoint group | High | Security Team approval in the playbook |
| Release a quarantined workload or host after the incident lead releases it | High | Security Team approval in the playbook |
| Block an incident's adversary addresses and domains through the indicator feed | High | Security Team approval in the playbook |
| Disable an account in Active Directory and revoke its Entra ID sessions | High | Security Team approval in the playbook |
| Remove an account's eligible and active administrative group memberships | High | Security Team approval in the playbook |
| Re-enable a contained account after the incident lead releases it | High | Security Team approval in the playbook |
| Suspend a workload or AI agent identity | High | Security Team approval in the playbook |

An approval request carries the incident record, the action requested, its target, and the target's containment disposition. The on-call ISSO or the ISSM decides within 15 minutes for severity 1 and within 1 hour otherwise. The decision is recorded before the action runs. If nobody answers in time, the action stays held, unless the CSSP judges the incident cannot wait. The CSSP may then run the playbook on its own authority, which pages the Security Team at once. The Security Team reviews or reverses every CSSP run by the next business day, and Splunk raises a run still unreviewed after a day.

**The playbooks.** *Traces to RS-3.1.1 to RS-3.1.3.* Each containment playbook automates the SOAR steps of one runbook, in the runbook's order, and the [playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml) (`infra/splunk/playbooks.yaml`) lists them. A playbook carries the IRP version its runbook was last reviewed against, so a revised runbook fails a check until its playbook is revised with it. A playbook starts from the incident's SOAR container, which a correlated finding raised. Only the Containment Operators and the CSSP Containment Operators may run one. Every step, including one that waits or is refused, writes its action, target, approver, and result to the incident record. An automated containment can therefore be reconstructed from the record alone.

The class of an action follows the table above. It depends on the target's asset class and the action's consequence, not on the action's name, so the same isolation runs unattended outside production and waits for approval inside it. Before an action that can disrupt a system, a guard refuses what no playbook may touch. The host guard refuses Tier 0 and ungrouped hosts, and the [workload guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/workload_guard.py) refuses an asset the containment register prohibits. The [identity guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/identity_guard.py) refuses break-glass and Tier 0 accounts, SOAR's own identities, and any service principal SOAR does not own. Each identity SOAR calls a platform with holds only the permissions its actions need. Splunk raises any step of the high class that ran with no approval recorded, unless the CSSP ran it under its own authority.

**Network isolation.** *Traces to RS-3.2.1.* Network containment acts at three enforcement points, each through its own API, as the [isolation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/isolation.yaml) sets out. At the hub firewalls, a tag on the address places it in the `kestrel-quarantine` dynamic group, whose deny rules come before every allow rule. In the data center fabric, an IP attribute moves the host into its segment's quarantine endpoint group, which stops it reaching other segments and other quarantined hosts. A data center host takes both, the firewall tag first. A contained host keeps two paths, its logs to security monitoring and its Defender sensor's channel to the tenant, and it is administered out of band. Tier 0, the IT/OT DMZ, the management network, security monitoring, and the forensics segment have no quarantine group, and each is contained the way the register names. An incident's confirmed adversary addresses and domains are blocked through the indicator feed for 30 days, which carries them to the firewall list, the DNS response policy zone, and Defender for Endpoint. The firewall list refreshes within the hour, and the other two load in the same run. Each action has its reversal, and a release waits for the incident lead's release on the incident record and the Security Team's approval. No playbook acts on network access control, which runs only at the operating sites. Traffic between two hosts in one cloud spoke subnet passes no point a playbook can change, so Defender XDR isolation covers it until each spoke has a quarantine security group.

**Containing an account.** *Traces to RS-3.2.2.* The incident lead records one of two determinations on the incident record, and each starts its own playbook. A compromised account is contained alone. A holder the incident identifies as a significant risk loses every account carrying their DoD ID number, and the ISSM joins that determination when an ISSO leads. The [account containment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/account-containment.yaml) holds both. The account is disabled within 1 hour of the determination, at any hour.

Each run acts in a fixed order, so nothing re-issues a token in between. Active Directory is the source of authority for every person account, so an Ansible Automation Platform job disables the account there and marks it with the incident. Splunk SOAR then revokes its Entra ID sessions and refresh tokens, which makes every application ask for a fresh sign-in. Last, it removes every eligible and active administrative group membership through PIM for Groups. The SOAR identity holds only the permissions that delete those schedules, so it can never grant a membership. A Tier 0 account becomes a task for the Tier 0 administrators, due within the same hour.

Reinstatement belongs to IT Operations, on the incident lead's release. It also waits until eradication has rotated every credential the account could reach. A significant-risk holder also needs the PSO's concurrence. The job re-enables only accounts marked with this incident, and the holder signs in again with their card. Administrative memberships are never restored by a playbook. The holder requests each one again through the Access Request.

**Endpoint response.** *Traces to DI-5.5.3 to DI-5.5.5.* Responders act on hosts in Defender XDR, under the device groups the [endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) (`infra/endpoint/response.yaml`) defines. Each host carries a tag that places it in one of three groups, and each group sets who acts there and what a playbook may do.

| Device group | Who acts | Automated investigation | Playbook isolation |
|---|---|---|---|
| KESTREL Tier 0 | The Tier 0 administrators, from a privileged access workstation, at the incident lead's direction | Recommends only | Never |
| KESTREL Production | The EDR Responders | Remediates after Security Team approval | After Security Team approval |
| KESTREL Non-Production | The EDR Responders | Remediates on its own | Unattended |

A device with no tag lands in Ungrouped devices, which is treated as Tier 0 until the Platform Team tags it. Before any playbook isolates a host, a guard reads the host's device group and its containment disposition below, and refuses Tier 0, an ungrouped device, or a prohibited asset. Isolation keeps the host's connection to the Defender service, so responders can still investigate it. Microsoft releases an isolation on its own after seven days, so Splunk raises one at six days, and the incident lead renews or releases it. A host is released when eradication is confirmed on the incident record, a full scan after eradication is clean, and its owning team agrees. Every live response session's command log is saved to the incident record before the session closes.

**Asset dispositions.** *Traces to RS-3.3.1, and closes PLAT-1219.* Each asset in a mission-essential or mission-critical system has a containment disposition, agreed in advance by its owning team and the Security Team. Automatic means SOAR may isolate it unattended, which this section allows only outside production. Approval means SOAR isolates it after the approver below agrees. Prohibited means no playbook isolates it, and responders use the manual containment named instead. The [containment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/containment.yaml) holds each disposition and its reason, and the inventory sync writes it to the asset's record in Assets. Enrichment then copies it onto the incident record, so the approver reads it beside the action requested.

| Asset | Disposition | Approver | Contained by |
|---|---|---|---|
| agw-dmz-edge | Prohibited | The incident lead, and the ISSM before a change that takes more than one application offline | A Platform Cloud Administrator blocks the offending source in the gateway's WAF policy, or removes the affected application's listener, through an emergency merge request at the incident lead's direction |
| aks-plat-prod | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| confluence-plat-prod | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| confluence-backup-plat-prod | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| istio-ingress-plat-prod | Approval | The ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| secrets-csi-plat-prod | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Suspend a workload or AI agent identity" |
| psql-kestrel-confluence | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| pe-psql-kestrel-confluence | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| stkestrelconfhomeva | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| pe-stkestrelconfhomeva | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| pe-kv-kestrel-plat-prod | Approval | The ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| pe-stkestrelbackupaz | Approval | The on-call ISSO or the ISSM | SOAR, under the row "Move a cloud workload into a Panorama quarantine policy" |
| entra-id | Prohibited | The ISSM, with a Tier 0 administrator | Disable the compromised accounts and revoke their sessions under the account row, which waits for approval |
| kv-kestrel-plat-prod | Prohibited | The ISSM, with a Tier 0 administrator | Revoke the compromised identity's grant and rotate the secrets it read, under Incident Eradication |
| law-kestrel-security | Prohibited | The ISSM | Revoke the compromised identity's role on the workspace, while records already exported stay in Splunk |
| stkestrelbackupaz | Prohibited | The ISSM | Revoke the compromised identity's role on the store, while version locks keep every copy unchanged |
| lb-hub-firewalls | Prohibited | The ISSM, with the Platform Team lead | Add a deny rule for the offending flow to the shared rule base through an emergency change |
| vm-hub-fw1 | Prohibited | The ISSM, with the Platform Team lead | Add a deny rule for the offending flow to the shared rule base through an emergency change, or drain the firewall from the load balancer if it is itself compromised |
| vm-hub-fw2 | Prohibited | The ISSM, with the Platform Team lead | Add a deny rule for the offending flow to the shared rule base through an emergency change, or drain the firewall from the load balancer if it is itself compromised |
| spare-aircraft-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-4 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| spare-gcs-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-1 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| spare-lre-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-2 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| spare-gdt-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-3 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| bench-sw-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-5 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| bench-gsfw-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-6 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| gs-spares-nios-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-8 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| gs-spares-nios-02 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-8 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| gs-bench-guardian-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-8 of the manual containment runbook, under the airborne rule in IRP Section 5 |
| gs-bench-ise-01 | Prohibited | The operations lead or the shift lead at that site | Fleet Operations runs procedure MC-8 of the manual containment runbook, under the airborne rule in IRP Section 5 |

**Ending remote sessions.** The Security Team can end any remote session within 15 minutes of deciding to. The ISSO on call or the ISSM approves, under the same timings as a playbook approval. A Platform Cloud Administrator then activates Contributor on the VDI spoke through PIM and runs [`end_sessions.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/end_sessions.py) from a privileged access workstation. It works in two ways:

- **One account.** It logs off every desktop session the account holds, in every host pool. A session is logged off by force rather than disconnected, since a disconnected session keeps running and its owner can return to it.
- **A whole pool.** It stops the pool's session hosts taking new sessions, then logs off everyone on them. The pool reopens only when the incident lead agrees.

Each run names its incident record, and its record of every call goes into that record. The proxy path ends when the account's sessions are revoked in Entra ID, through the account playbook above, so the account is also stopped from signing in again. Splunk SOAR takes over the desktop steps once its roles are defined in Phase 2. The Platform Team and the Security Team exercise the capability once a year, on a test account and the developer pool outside working hours.

**Fleet and ground segment actions.** *Traces to RS-3.3.1 to RS-3.3.3.* No playbook touches fleet systems or an operating site's admission control. Every fleet device is listed above as prohibited, so the SOAR guard refuses it. Fleet Operations runs every fleet action by hand, using the [Pre-Approved Manual Containment Runbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet-runbook.yaml). The [fleet containment ratings](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet-containment.yaml) rate each action by what it would do to a flight, in two states. An asset whose class cannot be established needs operations approval in both.

| Asset | While an aircraft under its control is airborne | On the ground |
|---|---|---|
| Ground control station | Prohibited | Operations approval |
| Launch and recovery equipment | Prohibited | Operations approval |
| Datalink | Prohibited | Operations approval |
| Aircraft | Prohibited | Operations approval |
| Ground segment network switch port | Operations approval | Fleet Operations may act |
| Ground segment firewall rule change | Operations approval | Operations approval |
| An operating site's conduit, cut at the data center side | Operations approval, limited to 4 hours | Fleet Operations may act, limited to 4 hours |
| Operating site services | Operations approval | Fleet Operations may act |

An operations approval comes from the operations lead or the shift lead at that site, since they hold the flight at that moment. The request carries the incident record, the action requested, its runbook procedure, and whether an aircraft is airborne. It reaches them three ways at once:

- The incident lead calls the site's operations cell on its recorded operations line, which the shift lead staffs whenever an aircraft is airborne.
- The request is posted to the fleet operations watch, which the operations console shows.
- The operations lead is paged.

If no one answers within 10 minutes, the action stays held. The incident lead then escalates to the Fleet Operations lead, and then to the PM. Nothing runs without an answer, and the answer is recorded on the incident record before any step runs.

Cutting a conduit holds any flight plan queued on F34, so it needs the operations lead's concurrence while a plan is pending. It also blinds OT monitoring at that site. After 4 hours the operations lead and the ISSM must renew the cut, or Fleet Operations restores the conduit. Before a station is isolated, the manual runbook recovers its airborne aircraft safely. The aircraft's lost-link procedure is the fallback if a station is lost in flight. Each runbook step names the safe state it needs, and each procedure names the degraded mode the site runs in. The operations lead pre-approved every procedure, and they are rehearsed only by discussion or on the simulator.

**Eradication.** *Traces to RS-3.4.1 to RS-3.4.3.* Each owning team eradicates at the ISSM's direction, and Fleet Operations does so only in a maintenance window or after landing. The [eradication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.yaml) sets three parts, and an incident cannot close until all three are recorded on its record. [`eradication.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.py) writes each incident's worksheet from its established scope.

- **Persistence.** Each affected system is hunted for every persistence class its platform can carry, from the earliest confirmed activity. The classes include the identity footholds of added application registrations, consent grants, and federation trusts. A system is rebuilt from its golden image or its OpenTofu root when the adversary held administrative control, touched the boot chain or the sensor, or left a foothold no class covers. A control-system device is reflashed with its vendor's signed firmware in a maintenance window instead.
- **Rotation.** Every credential the adversary could have reached is rotated, scoped from the identity inventory and the secrets register rather than from what was seen in use. Each kind rotates through the mechanism the AMP and the KMP already set. The order runs in four stages, so consumers move to new secrets before the credentials that read the vault change, and the krbtgt key is reset last. Splunk raises any service account or service principal that still presents a rotated credential.
- **Closure.** The entry vector is closed on every instance in the environment, not only on the compromised host. A rescan or a test verifies it, and a completed change record does not. Where no fix exists, the compensating control is recorded on the incident and a VPMP backlog item is ranked from its tier. A vendor's product closes through the vendor coordination record under Section 3.

**Returning to service.** *Traces to RS-3.6.1 and RS-3.6.2.* The Contingency Plan restores systems, but only from a source this plan's clean-state gate approves first. The [recovery register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/recovery.yaml) holds the gate and the watch that follows it.

- **The clean-state gate.** A backup, image, or model version qualifies only if it predates the earliest confirmed adversary activity, with a margin for uncertainty in that time. It must also pass a scan for the incident's indicators. [`restore_gate.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/restore_gate.py) picks the newest source that qualifies, and records the decision on the incident record before any restore starts. With no qualifying source, the system is rebuilt from its golden image or OpenTofu root, and only its data is restored selectively.
- **The recovery watch.** Each recovered system's hosts and accounts stay under a 30-day watch, and the incident's indicators become local threat intelligence for that period. Splunk raises a new service, scheduled task, account, or administrator sign-in on a watched host, which would pass unremarked elsewhere. A return of the adversary inside the window reopens the original incident. The watch ends only on the incident lead's recorded decision, and Splunk raises a watch that outlives its end without one.

---

## 6. Classified Data Spillage Notification

*Traces to RS-3.5.1, RS-3.5.2, RS-3.5.3, and RS-3.5.4.*

A spill is classified information found on a KESTREL system. The likeliest path is a high-to-low product carrying classified content, which KESTREL's content and marking checks catch. Another is classified text pasted into a language model prompt. Spill response runs separately from Section 3's incident reporting, on the deadlines security policy sets. The [spillage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/spillage.yaml) holds where copies can travel and what each team does, and a check in the Validate infrastructure workflow holds this section to it.

**Who is accountable.** Each role below is held by position, so the response does not wait on a name.

| Role | Held by |
|---|---|
| Leads the response and traces every copy | ISSM |
| Directs the sanitization method and receives every report | PSO |
| Determines the classification | The original classification authority |
| Releases held copies and accounts, with the PSO | The AO |
| Sanitize their own copies | The Data Team, Platform Team, ML Team, IT Operations, Fleet Operations, Mission Team 1, and the Security Team |

**Reporting.**

| Who is told | By whom | Deadline from discovery | Path |
|---|---|---|---|
| The ISSM | Whoever finds the spill | At once | Phone or in person |
| The PSO | The ISSM | 1 hour | Phone or in person |
| The AO | The ISSM | 4 hours, or sooner if the PSO directs | Secure phone, or the parent organization's classified network |
| The original classification authority | The PSO | As the PSO directs | The PSO's own channel |
| The CSSP | The ISSM | 4 hours | Secure phone |
| The IL6 enclave's owner, when the spill came through a high-to-low product | The ISSM | 1 hour, under the interconnection agreement | The enclave's security office, by secure phone |

No spill report travels over a KESTREL system or the Microsoft 365 DoD tenant, since either may hold the spilled content. Reports name the incident ID and never restate the classified content.

**Scoping.** The ISSM traces every copy from where the spill landed, using `infra/response/spill_trace.py`. The tool walks the register's copy classes from the landing class to every class a copy can flow into. It names each class's owner, how to trace it, and how to hold it. For a spill in training data, it also lists every model version trained on an affected record, from the lineage records. A copy can reach the data lake, training snapshots, models trained on them, onboard models, index entries and embeddings, prompt and response logs, and backups at every site. The CSSP's retained telemetry and the IL6 enclave's copies sit outside the boundary, so the ISSM reports the spill to their owners. Until the original classification authority decides, scoping assumes the highest classification the finder reported.

**Containment.** Each owning team first stops replication, so the copy count stops growing. Backup copy jobs, zone replication, synchronization clients, and mail forwarding pause for the affected systems. The team then suspends the accounts and access paths that reached the spill, rather than deleting them, so the exposure record the PSO needs survives. An aircraft carrying an affected model is held only once it is on the ground, never in flight. Every held copy and account stays held until the PSO and the AO release it.

**Sanitization.** The PSO directs the method for each copy, and the register records the method KESTREL proposes for each kind of media. Flash-backed media, such as aircraft storage modules and workstation drives, is destroyed. Cloud copies are cryptographically erased: clean content moves to a new key, and the old key is destroyed. A copy caught in a locked backup is sanitized by destroying that backup set's key, under the KMP, since retention lock prevents its deletion. Other disk copies are deleted with every version and then purged. A second member of the owning team, or the ISSO, verifies each action, and the incident record holds its method, media, serial, performer, and verifier. Affected people keep working from clean replacements, such as a fresh VDI desktop, spare storage modules, or the last certified model that no affected snapshot reaches.

---

## 7. Response Performance Metrics and Continuous Improvement

*Traces to RS-1.3.1 to RS-1.3.3, RS-2.5.4, and RS-3.7.1 to RS-3.7.3.*

The [response metrics dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/incident-response-metrics.yaml) in Splunk Enterprise Security tracks the measures below. The ISSM reports them in the monthly continuous monitoring report.

| Metric | What it measures |
|---|---|
| Mean time to detect | From the earliest evidence of adversary activity to the alert |
| Mean time to triage | From the alert to declaration or closure |
| Mean time to contain | From declaration to containment, by severity |
| Mean time to recover | From containment to the system's return to service |
| Open incidents | By severity, and by age |
| Acknowledgment adherence | The share of incidents acknowledged within Section 2's deadlines |
| Reporting adherence | The share of reports made within Section 3's deadlines |

*Traces to RS-2.5.4.* Each measure runs between two moments the incident record carries, such as its discovered, declared, contained, and recovered times. The [metrics register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/metrics.yaml) names each moment's field and who sets it. Each night a Splunk SOAR playbook builds one record per incident with [`metrics.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/metrics.py) and sends it to Splunk. Acknowledgment times come from the paging service's incident API, over the same F29 path pages use. Each acknowledgment is measured against its severity's window in Section 2, and each report against its deadline in Section 3. A moment the record does not yet carry leaves its measure empty rather than zero. The dashboard also shows open incidents by severity and by age, since an average hides one incident left open for a week. Exercises carry their own label and are left out, so the measures describe live response only.

**Lessons-learned review.** Every severity 1 or 2 incident ends with a review within 10 business days of closure. The incident lead runs it, with the responders, the owning team's lead, and the CSSP. Fleet Operations joins when the fleet was involved, and the ML Team when a model was. The review is blameless. Its findings name the detection that missed, the procedure that failed, or the design weakness behind the incident. They never name a person. Each finding becomes a Jira item, and design findings go to the PMO ISSE. Exercises feed their findings through the exercise program instead.

**Exercises.** *Traces to RS-1.3.1.* The response team runs two tabletops a year, one with an aircraft or ground segment scenario and one with an AI scenario. The [exercise program](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/exercises.yaml) holds each scenario packet, with the incident type it rehearses, the detections and runbooks the room walks, and the decisions it forces. Each AI scenario pairs two AI incident types, such as a prompt injection that becomes an agent acting outside its scope. The incident lead, the on-call analyst, the CSSP, and the owning team's lead sit at every tabletop. The government AO's representative, the PSO, and program counsel each join at least one tabletop a year. Fleet systems take part only by discussion. Every decision the room cannot reach becomes a finding, since a real incident would stall on it.

**The functional exercise.** *Traces to RS-1.3.2.* Once a year the responders run a seeded scenario with the real tools, namely Splunk Enterprise Security, Splunk SOAR, Jira Service Management, the paging service, Defender XDR, and Veeam. It runs in the exercise environment the training modules use, never in production, and its SOAR containers carry the exercise label, so pages reach only the participants. A functional exercise finds what a tabletop cannot, such as a lapsed permission, a changed console, or a paging step that fails silently. The CSSP and the owners of the plans an incident runs alongside take part, namely the Contingency Plan's recovery coordinator and restore team, the authority to activate the alternate site, and the fleet operations authority. The scenario must cross four handoffs. First, the incident lead runs the clean-state gate before any restore. Second, the ISSM drafts the AO report from what `reporting.py` lists. Third, a responder opens a CSSP assistance request. Fourth, the fleet operations authority decides station-only operation on the simulator, since the fleet joins in no other way. The [exercise program](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/exercises.yaml) holds the scenario and each cycle, and every finding enters the improvement register below.

**Tracking what reviews and exercises find.** *Traces to RS-1.3.3 and RS-3.7.2.* Every finding from a review or an exercise becomes an item in the [improvement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/improvements.yaml). Each item names the runbook, IRP section, detection, plan, or design it changes, with an owning team and a due date. It is also a Jira issue on that team's own backlog, so the fix is planned with the team's other work. A design finding is owned by the PMO ISSE. The security operations dashboard reports open and overdue items, the oldest item's age, and the closure rate over 90 days, separately for exercises and incidents. The ISSM reports the same measures in the monthly continuous monitoring report, so successive exercises show whether response is improving.

**Patterns across incidents.** *Traces to RS-3.7.3.* Every six months, the compliance review assistant reads the closed incidents, the held exercises, and the improvement register together, and names each cause, gap, or delay that recurs. It runs as the alert triage assistant's incident-patterns task, through the AI gateway. A pattern must quote at least two different incidents or exercises, so a single event never reads as a trend. The next lessons-learned review, led by its incident lead, accepts or rejects each pattern within 60 days. An accepted pattern becomes an improvement item that names it, owned and tracked like any other. The patterns and decisions are filed in [`patterns.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/patterns.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/patterns.py) fails an improvement item that names a pattern nobody accepted.

---

## 8. Cyber Defense Service Provider Coordination

*Traces to RS-1.7.1, RS-1.7.2, RS-1.7.3, and RS-1.7.4.*

KESTREL's CSSP works under its service agreement, which defines its detection and response role, its analysts' VDI access, and its containment playbooks. The CSSP confirmed this split in writing on 2028-02-02. The agreement's KESTREL annex then set the terms below, and [`tools/cssp/agreement.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/agreement.yaml) records them. A check holds that record, this table, and Splunk's feed to the CSSP to the same terms. The ISSM reviews the annex with the CSSP each year, and whenever KESTREL's boundary, reporting obligations, or telemetry change.

**Analyst access.** The CSSP's analysts reach Splunk under F17 from their own VDI host pool, which sits on a subnet of its own. The hub firewalls admit that pool alone to Splunk's search heads, over TLS, through the rule `f17-cssp-pool-to-monitoring`. The pool reaches no other KESTREL system, and its desktops pass nothing but display and sign-in to the analyst's device. Until the pool is deployed, the CSSP works only from the telemetry KESTREL forwards to it over F11 and F31. The containment playbooks start in Phase 2, as the interim IRP notice above says.

| Function | The CSSP | KESTREL's Security Team |
|---|---|---|
| Monitoring | Around the clock, from all telemetry Splunk forwards | Business hours, plus the on-call analyst |
| Triage | First triage of every alert | Confirms and declares incidents |
| Incident declaration | Recommends declaration through the incident record | The Security Team declares, and its direction prevails during an incident |
| Threat intelligence | Supplies advisories and indicators, which land on incident records automatically | Vets each indicator before use |
| Containment | Runs the pre-approved playbooks when an incident cannot wait | Approves and runs every other action, or directs the owning team |
| Reporting | Reports to the DoD reporting chain | Reports to the AO |

**Telemetry.** Every Splunk indexer forwards every index to the CSSP's receiver over TLS 1.2 with acknowledgment, so the CSSP sees cloud and on-premises records alike. The CSSP keeps the feed for 12 months, and KESTREL does not count that copy toward its own retention. An indexer that sends the CSSP nothing for 15 minutes raises a High finding. The Logging Administrators restore the feed, since only they administer Splunk, and tell the CSSP's operations center how long it was down.

**Reporting.** The Security Team tells the CSSP of every declared incident through Jira Service Management, at declaration. When the service desk is down, the on-call analyst calls the CSSP's operations center on the secure phone instead. The CSSP reports onward to the DoD reporting chain within the timeline CJCSM 6510.01B sets for the category. The CSSP tells the Security Team of what it finds through its operations center and the incident record.

**Directives.** The ISSM receives each CSSP directive, acknowledges it to the CSSP within 24 hours, logs it in Jira Service Management, and assigns an owning team. The directive is also entered in the agreement record with its deadline, and the check fails on any entry missing an owner or a deadline. The owner acts by the directive's deadline. The ISSM closes the directive with evidence and confirms closure to the CSSP. A directive that cannot be met by its deadline goes to the CSSP and the AO with a plan before the deadline passes, and the record shows when it went.

**Advisories.** *Traces to RS-1.7.4.* No one copies a CSSP advisory into an incident record by hand. A Splunk SOAR playbook pulls the CSSP's advisory collection over F31 every 15 minutes, as STIX 2.1 reports over TAXII 2.1, asking only for what was added since its last pull. [`advisories.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/advisories.py) matches each advisory's indicators, CVEs, and ATT&CK techniques against every open incident record. A match becomes an internal comment on each incident it matches. An advisory that matches nothing, or is malformed, goes to the CSSP Advisories queue, which the on-call analyst triages each business day, so nothing the CSSP sends is dropped. Each pull records its result in Splunk, and two hours without a successful pull raises a High finding for the Security Team.

**Asking the CSSP for help.** A responder opens a CSSP assistance request from the incident record, which links it. Jira Service Management sends it to the CSSP's operations center over F11, and the CSSP's ticket number and each status change come back onto the request. The responder follows the request from the incident record rather than by phone. When the service desk is down, the secure phone to the CSSP's operations center is the fallback. KESTREL has no isolated enclave the feed cannot reach, so no scheduled transfer is needed.

---

## Appendix: Referenced Companion Documents

Each runbook is versioned against the IRP version it was last reviewed with, and is reviewed with this plan. The cloud and AI/ML runbooks are written, and the [Incident Response Runbooks](Incident-Response-Runbooks) page holds them.

**Cloud Platform-Native Incident Response Runbooks** *(RS-1.1.1 and RS-1.1.2)*: Five runbooks cover an exposed storage service, a stolen workload identity, and a compromised subscription or control plane. The others cover an unauthorized compute workload and an exposed Key Vault secret. Each uses the cloud provider's native response actions, and a Defender for Cloud finding selects it by alert type and is bound to the incident record. The Security Team wrote them with the Platform Team.

**AI/ML Incident Runbooks** *(RS-1.1.3)*: One runbook for each AI incident type in Section 2, including a lost aircraft. Each names the detection that raises it and its model action, such as a rollback, withdrawing a model version, or suspending an agent's identity. Each starts by finding every deployment of the affected version. The ML Team wrote them, with Fleet Operations for the aircraft runbooks.

**Pre-Approved Manual Containment Runbook** *(RS-3.3.3)*: The manual isolation steps for each asset type in the ground segment, in [`fleet-runbook.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet-runbook.yaml). It covers the safe state each step needs and the safe recovery of airborne aircraft before a station is isolated. Fleet Operations wrote it in Phase 2, and the operations lead pre-approved it.

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer. It approved Sections 1, 2, 3, 6, and 8 as the interim IRP, version 1.0, in [CCB-2027-088](Configuration-Control-Board-Decision-Log). The CSSP confirmed the split in Section 8 on 2028-02-02, before that approval. The board then approved each later version as a change to the plan, and the table below names the decision for each.

| Version | Decision |
|---|---|
| 1.1 | [CCB-2027-109](Configuration-Control-Board-Decision-Log) |
| 1.2 | [CCB-2027-116](Configuration-Control-Board-Decision-Log) |
| 1.3 | [CCB-2027-120](Configuration-Control-Board-Decision-Log) |
| 1.4 | [CCB-2027-133](Configuration-Control-Board-Decision-Log) |
| 1.5 | [CCB-2027-134](Configuration-Control-Board-Decision-Log) |
| 1.6 | [CCB-2027-138](Configuration-Control-Board-Decision-Log) |
| 1.7 | [CCB-2027-145](Configuration-Control-Board-Decision-Log) |
| 1.8 | [CCB-2027-147](Configuration-Control-Board-Decision-Log) |
| 1.9 | [CCB-2027-152](Configuration-Control-Board-Decision-Log), [CCB-2027-154](Configuration-Control-Board-Decision-Log) |
| 1.10 | [CCB-2027-155](Configuration-Control-Board-Decision-Log), [CCB-2027-156](Configuration-Control-Board-Decision-Log) |
| 1.11 | [CCB-2027-159](Configuration-Control-Board-Decision-Log) |
| 1.12 | [CCB-2027-166](Configuration-Control-Board-Decision-Log) |
| 1.13 | [CCB-2027-174](Configuration-Control-Board-Decision-Log), [CCB-2027-175](Configuration-Control-Board-Decision-Log) |
| 1.14 | [CCB-2027-188](Configuration-Control-Board-Decision-Log) |
| 1.15 | [CCB-2027-190](Configuration-Control-Board-Decision-Log) |
| 1.16 | [CCB-2027-217](Configuration-Control-Board-Decision-Log) |

Version 1.16 is the plan in force. Its Sections 4, 5, and 7 entered the plan through these decisions. No decision has approved the whole plan as one document, so the plan has no version 2.0. This restatement answers IA-2030-01-05 under POAM-2030-022, and [CCB-2027-208](Configuration-Control-Board-Decision-Log) records it.

**Circulated To:** the Security Team, the Platform Team, IT Operations, the Data Team, the ML Team, Fleet Operations, every team lead, the PSO, the privacy officer, the foreign disclosure officer, program counsel, and the CSSP.

**Approval Date:** 2028-02-03, for the interim IRP, and 2029-10-22 for version 1.15.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor. The first review is due by 2029-02-03. The Incident Response Runbooks are reviewed with the plan, and each runbook records the plan version it was last reviewed with.

**How a review runs.** *Traces to RS-4.1.3.* The ISSM reads each section against what KESTREL has built, the registers it cites, and the items open from exercises, incidents, and lessons-learned reviews. Each finding and its correction go into the [IRP review record](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/irp-reviews.yaml), and a check holds the runbooks to the latest version reviewed. Items from Exercise Findings and Plan Update Tracking and from lessons-learned reviews are absorbed as they arrive, not held for the yearly review. Each revision is circulated to everyone under Approval.

**Revision Triggers:**
- A change to the response team, its roles, or its resourcing
- A change to KESTREL's reporting obligations or the CSSP's service agreement
- A change to the criticality or severity models, including approval of the business impact analysis
- A change to the systems this plan covers, such as the fleet's integration in Phase 3
- A problem found during an incident, an exercise, or the plan's own execution
- A product substitution recorded in the Security Implementation Plan, for any product this document names
