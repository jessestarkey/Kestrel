> **Notional system.** KESTREL is fictional. This page stands in for a governing document in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Risk Management Program Charter.

# KESTREL Risk Management Program Charter

This charter sets out how KESTREL scores, accepts, and ranks risk, and how it watches the threats that create it. It is the machinery KESTREL uses to run the RMF well, not a restatement of the RMF. It carries out the design decisions in the [Risk section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/12-risk.md). The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/12-risk.md) is the record of each product selection.

The risk register, the Security Assessment Plan, the SAR, the RAR, and the POA&M stay separate documents under their own names. This charter sets the method and criteria they are built and scored against.

**NIST Control Mapping:** None for the charter as a whole. It bundles the Risk focus area's methods for the people who apply them, and each section carries its own mapping.

> **When each section takes effect.** Sections 1, 2, and 6 take effect in Phase 1, since the first findings, acceptances, and backup objectives need them. Sections 3, 4, and 5 take effect in Phase 2. That is when the Security Team names its threat intelligence analyst and the ranking model is built. Section 7 takes effect in Phase 3, when the first technologies reach adoption discussions.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Charter Version | 0.18 |
| Date | 2029-12-31 |
| Prepared By | PMO ISSE, with the ISSM, the program manager, the intelligence mission leads, and Fleet Operations' operations lead |
| Approved By | Each section's own authority, as listed under Approval |
| Source SADD Version | 0.5 |
| Source SIP Version | 0.4 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | PMO ISSE | Initial draft |
| 0.2 | 2026-11-25 | PMO ISSE | Kept threat model findings on the Threagile method's own severity, and re-scored under this charter's method when carried into the risk register |
| 0.3 | 2027-11-18 | PMO ISSE | Named the plans that use Section 1's units, and recorded Section 1's approval |
| 0.4 | 2027-11-19 | Program manager | Added signing and releasing to Section 6's processes, as the Contingency Plan already listed it, stated when an outage is intolerable, and recorded Section 6's approval |
| 0.5 | 2028-01-10 | Program manager | Split Section 6's results into recovery objectives, from outages alone, and mission criticality, the worse of an outage and a wrong or compromised output |
| 0.6 | 2028-01-10 | PMO ISSE | Renamed Section 6 to match the SABER template's Impact Ratings title, with no change to its approved content |
| 0.7 | 2028-03-01 | Program manager | Recorded the AO's approval of Section 2, with each tier's reason, the AO's delegation in the authorization record, the transition rule for acceptances under an old band, and the first review date. The tier and ladder tables are now generated from the approved statement |
| 0.8 | 2028-03-27 | PMO ISSE | Pointed Section 2 and the appendix to the Risk Acceptance Process, which applies the ladder to each request, with no change to the approved bands |
| 0.9 | 2028-07-18 | PMO ISSE | Replaced the worked examples and the training paragraph in Section 1 |
| 0.10 | 2028-08-05 | PMO ISSE | Recorded the full business impact analysis and its review in Section 6 |
| 0.11 | 2028-09-11 | PMO ISSE | Added the threat intelligence program and its analyst function to Section 3 |
| 0.12 | 2028-10-18 | PMO ISSE | Approved Section 5, the remediation ranking model, built on the VPMP tiers, with its weekly forum and quarterly recalibration |
| 0.13 | 2028-11-14 | PMO ISSE | Recorded the first annual reviews of Sections 1 and 2, which changed no scale, tier, or band, and set Section 2's next review |
| 0.14 | 2028-12-13 | PMO ISSE | Added the DC3 source, indicator vetting, and the hand-off to detection to Section 3 |
| 0.15 | 2029-02-17 | PMO ISSE | Added Section 7, emerging technology risk assessment, pending its approver |
| 0.16 | 2029-04-05 | PMO ISSE | Added the Security Assessment Plan to Section 3, and the threat landscape and indicator sharing to Section 4 and the appendix |
| 0.17 | 2029-06-22 | PMO ISSE | Added the emerging technology watch list to Section 7 |
| 0.18 | 2029-12-31 | PMO ISSE | Rewrote the threat intelligence maturity paragraph in Section 3 around a yearly CTI-CMM assessment, and added ACC-2029-002 to Section 1's scoring examples |

---

## Purpose and Scope

This charter is the single reference for everyone who scores, accepts, or ranks risk on KESTREL. It covers the whole authorization boundary, including the UAS fleet, the ground segment, and KESTREL's AI models and agents. It binds the Security Team, the team leads, the PMO ISSE, the program manager, and the AO. Each section revises on its own trigger, as Periodic Review and Revision lists.

---

## 1. Risk Assessment Methodology

*Traces to RK-1.1.1, RK-1.1.2, and RK-1.1.3.*

**NIST Control Mapping:** PM-9 (partial).

**The model.** KESTREL uses one semi-quantitative method based on NIST SP 800-30. Likelihood and impact are each scored from 1 to 5, and their product gives the rating. Every risk in the risk register is scored this way, and nobody keeps a private scale for it.

**Likelihood.**

| Score | Meaning | Evidence the scorer must hold |
|---|---|---|
| 5 | Exploited now, or certain within a year | Known exploitation in the wild, or a working exploit against KESTREL |
| 4 | Likely within a year | A public exploit, and a reachable path to the weakness |
| 3 | Possible | A reachable path, but no public exploit |
| 2 | Unlikely | Reaching it needs an insider or a prior compromise |
| 1 | Rare | Needs several unlikely conditions at once |

**Impact.** Impact is anchored to the CCSD's categorization, to mission effects, and to privacy harm to individuals.

| Score | Meaning |
|---|---|
| 5 | Could cost an aircraft, compromise the command link, expose CCSD row 13's keys, or tamper with a certified model or signed release |
| 4 | Stops a mission process, exposes partner data, or causes serious privacy harm |
| 3 | Degrades a mission process, or exposes CUI inside the boundary |
| 2 | Disrupts development or analysis with no mission effect |
| 1 | No meaningful effect |

**Rating.**

| Likelihood × impact | Rating |
|---|---|
| 1 to 3 | Very Low |
| 4 to 6 | Low |
| 8 to 12 | Moderate |
| 15 to 16 | High |
| 20 to 25 | Very High |

A likely row 13 key exposure scores 4 × 5 = 20, so the top band is reachable.

**Worked examples.** These are KESTREL's own scored findings from the risk acceptance register, plus one threat model finding that was scored wrong at first. [`scoring-training.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/scoring-training.yaml) holds them, and a check confirms each still matches the register and the bands above.

| Example | Score | Why |
|---|---|---|
| ACC-2028-001: the Confluence shared home's NFS share admits any host that reaches its private endpoint | 2 × 3 = 6, Low | Reaching the endpoint already needs a foothold inside the spoke, and the attachments are CUI inside the boundary |
| ACC-2028-003: the DMZ gateway has no recorded containment disposition | 2 × 4 = 8, Moderate | Quarantining the gateway stops every mission application behind it, so impact is 4 although nothing is exposed |
| ACC-2028-004: the automation controller's database runs PostgreSQL 15 past its end of life | 2 × 3 = 6, Low | End of life raises no score by itself, and likelihood stays 2 until a vulnerability with a reachable path is published |
| ACC-2029-002: third-party text could steer the coding agent to push source code or a weakness out through a merge request | 2 × 4 = 8, Moderate | Each compensating measure narrows one leg of the composition but removes none, and a planted weakness would reach every release |
| EX-1: prompt injection through a retrieved report steers the mission-planning agent | 3 × 2 = 6, Low at first, then 3 × 5 = 15, High | The scorer rated the analyst assistant's output, not the agent's tool use. A steered flight plan an operator approves could reach an aircraft, which is impact 5. |

The last example is the one the training dwells on. Score the worst thing the component can do, not the thing it usually does.

**Threat model findings.** Threat models built with the program's custom Threagile image rate each finding on that method's own scale, from Low to Critical. That severity stays in the threat model and its report, where it orders the owning team's work. A finding the PMO ISSE carries into the risk register is re-scored there under this method, from the evidence behind it. The register never holds a Threagile severity.

**Training.** The ISSM, the ISSOs, and every team lead train on these examples each year, and nobody scores a risk for the register without training in the last 12 months. The PMO ISSE runs the training. Each attendee scores every example before the session, and the session works through each miss, which the training record keeps. When a new acceptance shows a scoring lesson the examples lack, the PMO ISSE adds it before the next session.

**Recalibration.** The PMO ISSE reviews the method each year. An earlier review follows if ratings cluster at one end, or if the AO or the steering committee overturns a score. A shift in the mission, categorization, or threat picture also triggers one. After any change to a scale, the ISSM re-scores every open risk, so two vintages of rating never coexist.

**Where these units are used.** These ratings are the units every other risk decision on KESTREL uses, so none keeps a scale of its own. Section 2's tolerance bands and Section 5's priority score read them directly. The SCRM Plan scores supply chain findings on this scale, and the VPMP and the AISP rate exceptions and test shortfalls on it. The ASP's release score maps onto it, since a release scoring 20 or less carries Very Low residual risk. A change to a scale or a band is therefore a change to each of these, and the recalibration updates them in the same cycle.

---

## 2. Risk Appetite, Tolerance, and Acceptance-Authority Tiering

*Traces to RK-1.2.1, RK-1.2.2, and RK-1.2.3.*

**NIST Control Mapping:** PM-28 (partial) and PM-9 (partial).

**The statement.** The program manager drafted KESTREL's risk appetite statement, and the AO approved it. KESTREL's appetite is lowest where a failure could reach an aircraft or a key. It is moderate for analytic availability and for development. The bands are written in Section 1's ratings, so a scored risk lands in a band without translation. The [approved statement](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/appetite.yaml) generates the table below, and a check in the Validate infrastructure workflow holds it to Section 1 and the CCSD.

<!-- tiers:start -->
| Tier | What it covers | Carried without further action | Treated, or accepted under the appendix's table | Never carried | Why |
|---|---|---|---|---|---|
| Flight safety and keys | CCSD rows 6, 8, 10, and 13, namely command and control, certified models, signed releases, and key material | Very Low | Low and Moderate | High and Very High | These are the rows rated High, where a failure can cost an aircraft or put an adversary's model or command on one. KESTREL gives up schedule here before it carries risk. |
| Mission data | Every other CCSD row, in production | Very Low and Low | Moderate and High | Very High | A failure here degrades a product or exposes CUI inside the boundary, which analyst review and the certification gate catch before it reaches an aircraft. Delivery may carry Low risk to keep products moving. |
| Analytic availability and development | Dev/test spokes, training scratch, experimentation, and the availability of analytic processes | Very Low and Low | Moderate and High | Very High | Nothing built here reaches production without passing a gate, and an analytic outage is tolerable for a day. KESTREL trades some risk here for the speed development needs. |
<!-- tiers:end -->

"Never carried" means no authority accepts it. The affected function stops, or the risk is treated until it drops below that band. The flight safety and keys tier always covers the CCSD rows rated High and no others, so a CCSD revision that raises a row moves it into the tier.

**Why authority attaches to roles.** The AO accepts every risk. A standing AO delegation lets the PMO ISSE accept the lowest bands, within a ceiling the AO set. The [interim authorization to test](Interim-Authorization-to-Test) records it, and the ATO decision carries it forward. The delegation names a role, not a person, so it survives a change of holder without reissue. The accepting authority is never the team whose delivery the risk blocks. The appendix holds the band-to-authority table, and the [Risk Acceptance Process](Risk-Acceptance-Process) sets how a request reaches the entitled role and how each acceptance expires and is decided again.

**When the authority is unavailable.** A request the PMO ISSE cannot reach goes to the AO. A request the AO cannot reach waits. Nobody else accepts risk on their behalf. The finding stays open, with its compensating measures in place, until the authority decides.

**Review.** The statement is reviewed each year with the steering committee, alongside Section 1's method, since the bands move with its scales. The first review, on 2028-11-14, kept every tier and band, and the next is due by 2029-11-18. It is reviewed sooner after a mission, categorization, or threat change. It is also reviewed when the acceptance record shows a band routinely exceeded and accepted anyway, since the tolerance has then already shifted. Each review reads every acceptance granted since the last, by tier and band. When a band moves, an acceptance granted under the old band stands until its own expiry. Its next quarterly re-review decides it against the new band, and the outcomes that read the ladder are re-run in the same cycle.

---

## 3. Threat Intelligence Program Charter

*Traces to RK-2.1.1, RK-2.1.2, and RK-2.1.3.*

**NIST Control Mapping:** PM-16 (partial).

**Takes effect in Phase 2.**

**Intelligence requirements.**

1. Which adversaries target ISR and unmanned systems, and how?
2. How are datalinks, GNSS, and navigation being attacked?
3. How are AI supply chains and models being attacked, including foundation models and agents?
4. What is being exploited in the products KESTREL runs?

**Sources.**

| Source | Answers | How it reaches KESTREL |
|---|---|---|
| The CSSP | 1, 2, 4 | Advisories and indicators as STIX over TAXII on F31 |
| DoD intelligence products | 1, 2, 3 | Sanitized releases through a cleared government point of contact and the CSSP |
| CISA's Known Exploited Vulnerabilities catalog | 4 | Imported daily into Splunk |
| MITRE ATT&CK, ATT&CK for ICS, and ATLAS | 1, 2, 3 | The technique taxonomy in Section 4 |
| Vendor advisories, such as Microsoft's and Palo Alto Networks' | 4 | Each vendor's security notification service |
| DC3's DIB Cybersecurity program | 1, 4 | Indicators DC3 shares with the performer, passed to the analyst as STIX |

Much of what answers requirements 1 to 3 is classified. Only releasable content enters KESTREL, through the cleared point of contact. The [threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml) records each requirement with the decision an answer would change, and each source with its handling and cost. A check holds this section to it.

**Sources considered and declined.** KESTREL buys no commercial feed. The CSSP already aggregates commercial feeds into its advisories, so a second subscription would buy the same indicators twice. Requirement 4's gaps are weighed against that choice at each yearly review. KESTREL joins no separate sharing community, such as an ISAC. It contributes through the CSSP, which relays to DoD's sharing community, and a second membership would open a release path the ISSM does not control.

**Dropping a source.** The Security Team reviews every source each year. A source that answers no requirement, or produces nothing used for two quarters in a row, is dropped at that review. A source's recurring cost is also reviewed when its contract renews.

**Indicator vetting.** *Traces to RK-2.3.2.* No inbound indicator reaches detection until it is vetted. A Splunk SOAR playbook pulls the CSSP's indicator collection over F31 each hour, and indicators that arrive another way, such as DC3's through the performer, enter the same queue. The vetting script rejects an indicator in four cases. Its producer is not a source above, it has expired or is older than 180 days with no expiry, it names nothing KESTREL collects, or its confidence is missing or below 30. Appearing on a list is no claim of its own, so an indicator with no tie to a requirement loses 30 points. An indicator is admitted at a confidence of 50 or more, and the analyst decides the rest from the vetting queue each business day. The [vetting script](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/indicators.py) applies the rules the register sets.

**Hand-off to detection.** *Traces to RK-2.3.3.* Each hour the playbook hands the admitted indicators to Indicator of Compromise (IOC) Feed Management as one STIX 2.1 bundle. Every indicator carries its source, the confidence vetting set, and its expiry, and the script refuses a bundle that lacks any of them. An indicator that arrived without an expiry takes its observable's lifetime, such as 30 days for an address. A hand-off missing for four hours raises a finding for the Security Team.

**Sharing participation.** *Traces to RK-2.3.1.* KESTREL takes part in three programs, each under its own agreement. First, the CSSP's indicator exchange, under the service agreement, is the only one KESTREL both receives from and contributes to. Second, the DoD intelligence producers' sanitized releases arrive under the producers' handling terms, held by the cleared point of contact. Third, DC3's DIB Cybersecurity program reaches KESTREL through the performer's own framework agreement with DoD, and it covers only the performer's network and laptops. KESTREL receives from the second and third and never reshares what they send.

**Contributing indicators.** KESTREL contributes an indicator only after the ISSM records a release determination in the Indicator Release queue. The PSO joins the determination when the activity behind the indicator involved cleared personnel or reached the IL6 enclave's boundary. Each contribution is signed with KESTREL's own STIX identity and marked TLP:GREEN or TLP:AMBER, and it carries its confidence, its expiry, and the determination behind it. The release script withholds anything derived from the DoD producers or DC3, and anything naming one of KESTREL's own addresses or domains. A Splunk SOAR playbook writes released indicators to the CSSP's contribution collection over F31, and nothing shared crosses the cross domain solution.

**The analyst function.** The function is defined by position, the threat intelligence analyst in the Security Team, and the ISSM is accountable for it. It takes half of one security analyst position, since that analyst also stands in the on-call rotation. KESTREL funds no more, so the charter states the function as half a position rather than a team. The ISSM names the holder in writing, and a change of holder changes nothing else in this section. The role needs a Secret clearance to work with the cleared point of contact, fluency in ATT&CK, ATT&CK for ICS, and ATLAS, and working knowledge of STIX and TAXII. The analyst produces the monthly threat brief, the threat landscape register, and the threat assessments for the risk register, and vets every indicator before detection uses it. The analyst reads KESTREL only through the Security Readers group, and trains under the Security Roles curriculum each year. KESTREL staffs the role itself. The CSSP's analysts cover leave and surges under its service agreement, working to the same requirements, and the ISSM keeps the tasking.

**Maturity.** *Traces to RK-2.1.3.* The ISSM assesses the function each year against version 1.3 of the Cyber Threat Intelligence Capability Maturity Model (CTI-CMM), which scores practices from CTI0 (Pre-Foundational) to CTI3 (Leading). The program aims at CTI2 (Advanced) in every dimension, since the leading level would need a dedicated team. The assessment scores four dimensions: requirements coverage, source usefulness, the analyst's throughput, and whether any product changed a decision. That last dimension counts only a changed detection, remediation order, or risk score, and names each one, so volume never earns a score. Each dimension below the target becomes a shortfall with an action and a Jira improvement item. A shortfall that leaves KESTREL exposed also names the open risk register entry that holds the exposure. The register records each assessment, and the first scored two dimensions at CTI1, both now shortfalls.

---

## 4. Threat Landscape Monitoring and Reporting

*Traces to RK-2.2.1, RK-2.2.2, and RK-2.2.3.*

**NIST Control Mapping:** RA-3(3) (full) and PM-15 (partial).

**Takes effect in Phase 2.**

**What gets tracked.** An actor or campaign is tracked when it targets ISR or unmanned systems, DoD cloud tenants, or AI models. It is also tracked when it exploits a product KESTREL runs. The register stays at ten entries or fewer, so the analyst can say what each means for KESTREL. Each entry records what the actor targets, how it gains and keeps access, and what KESTREL would see if it were present. That last field names the Splunk sources where the activity would show, so the threat hunting program can hunt from it. Attribution is not the point. Tradecraft and targeting are what the register is for. The [threat landscape register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/landscape.yaml) holds six entries today, and a check holds it to this section.

**New techniques.** The analyst maps each new technique against the detections built in Splunk Enterprise Security. Techniques are named in MITRE ATT&CK, including its Mobile matrix for radio jamming, ATT&CK for ICS, and ATLAS, so new activity compares against prior coverage. Each technique takes the status the [detection coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml) gives it, or not-listed when no threat model names it yet. A technique that would succeed against KESTREL today becomes a finding in the risk register, scored under Section 1, through the threat-brief route. Where an open entry already holds the same weakness, the owner records the technique on that entry instead, so the register holds no duplicate. A technique nothing detects, or one the coverage statement does not name, also goes to Addressing Detection Gaps (`DE-1.1.3`). Datalink jamming and spoofing, and ATLAS techniques against models, are watched first.

**The threat brief.** The analyst sends a threat brief to the steering committee and the risk register each month. Each brief covers:

- What changed since the last brief
- Which KESTREL controls or detections the change bears on
- What the analyst recommends, and who must decide

A change that cannot wait goes to the ISSM at once. The [brief generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat_brief.py) drafts each brief from the register, and the analyst edits the draft before it goes out. The brief in the last month of each quarter is also the quarterly threat landscape assessment. It states what changed over the quarter, and it supplies the threat context for the Risk Assessment Report and the Enterprise Remediation Ranking Model. Decisions the brief asks for are tracked through Governance Decision/Action Item Tracking (`GV-1.4`).

---

## 5. Enterprise Remediation Ranking Model

*Traces to RK-3.1.1, RK-3.1.2, and RK-3.1.3.*

**NIST Control Mapping:** PM-4 (partial).

**Took effect in Phase 2.**

**What it builds on.** The ranking adds no scale of its own. Each finding arrives already rated by the record that owns it. A vulnerability carries its VPMP tier, which CISA BOD 26-04's decision model sets from exposure, known exploitation, automatability, and technical impact (VPMP Section 2). A directive carries its compliance date (VPMP Section 6). A register risk carries its Section 1 score and its Section 2 tolerance tier, and every asset carries the mission criticality Section 6 gives its processes. The ranking only decides which deadline is worked first.

**The ranking.** One ranking in Jira orders remediation across every team, from the service desk's VULN and EXPO queues, the POA&M, and the risk register's treated entries. The [ranking model](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/ranking.yaml) generates the tables below, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_ranking.py) fails if the model stops matching the VPMP's tiers or the business impact analysis's ratings.

<!-- ranking:start -->
| Class | Worked | Rule |
|---|---|---|
| 1 | A directive deadline | The finding is named by an open IAVM notice or CYBERCOM order, whose compliance date governs |
| 2 | Known exploited, where it hurts most | The VPMP tier is 3-day-triage, or the flaw is in CISA's KEV catalog and the asset is public-facing, Tier 0, or fleet equipment |
| 3 | Everything else | By priority score |

| Input | Values |
|---|---|
| Base score | A register risk's Section 1 score, or for a vulnerability the floor score of its VPMP tier: `3-day-triage` 20, `3-day` 20, `14-day` 15, `60-day` 8, `next-upgrade` 4 |
| Tolerance weight | 1 when the base score's rating is carried in its Section 2 tier, 1.5 when it must be treated or accepted, and 2 when it is never carried |
| Criticality weight | 3 for mission-critical, 2 for mission-essential, 1.5 for mission-support, 1 for administrative |
| Effort factor | 1 for under a day, 1.5 for under a week, 2 for longer |

Priority score = base score × tolerance weight × criticality weight ÷ effort factor. Ties go to the earlier deadline, then the older finding, then the lower record ID. Model version 1.
<!-- ranking:end -->

A vulnerability's base score is the floor of the Section 1 rating its tier corresponds to, so a `14-day` finding enters as High and a `60-day` finding as Moderate. Known exploitation and exposure therefore count once, through the tier, rather than again as bonuses. Effort is in the score because a ranking that ignores it gets worked from the bottom anyway. Fleet work happens only in OT maintenance windows. A fleet item keeps its rank and waits for the next window, while the rest of the ranking is worked in order.

**The weekly forum.** The ISSM chairs a weekly forum of the team leads and the PMO ISSE. Each lead states the team's remediation hours for the week, and the forum assigns work in rank order until those hours are spent. Working an item out of order is a deviation, recorded in Jira with the item, its rank, the item it jumped or was deferred behind, the reason, and the approver. The ISSM approves a deviation inside one team's queue. The steering committee approves one that moves capacity between teams or defers a directive or a known exploited item, through its decision log. A deviation that moves a POA&M milestone rebaselines that item under the POA&M procedure, so no second schedule exists. A finding no capacity can reach before its deadline goes to the [Risk Acceptance Process](Risk-Acceptance-Process). Each month the forum reports its deviations, by direction and reason, to the steering committee. An unrecorded deviation means the model has been replaced without anyone saying so.

**Recalibration.** The PMO ISSE recalibrates the model each quarter, first by 2029-03-31. Each recalibration reads the deviation log and the flaws exploited in the wild or against KESTREL that quarter. A weight overridden in the same direction three times since the last recalibration brings the next one forward, within 30 days. A change to Section 1's scales, Section 2's bands, the VPMP's tiers, or Section 6's ratings does the same. Any change raises the model's version, and the whole backlog is re-ranked, so the queue holds one vintage of priority.

---

## 6. Business Impact Analysis Methodology and Impact Ratings

*Traces to RK-3.2.1, RK-3.2.2, and RK-3.2.3.*

**NIST Control Mapping:** PM-11 (partial).

**Who does it.** The program manager owns the business impact analysis. The intelligence mission leads and Fleet Operations' operations lead set how long each process can be lost.

**Processes.** The analysis covers every mission process. Today those are:

- Flying and controlling the aircraft
- Signing and releasing software and models
- Collecting and ingesting data
- Detecting and analyzing
- Releasing to partners
- Retraining models

Each process is mapped to its CCSD rows. It is traced to what it depends on, such as identity, the PKI, the hubs and circuits, and the security monitoring platform.

**Consequences and horizons.** Each process is scored on what is lost after 1 hour, 4 hours, 24 hours, and 7 days of outage. It is scored against four consequences:

- Flight safety
- Mission effect, such as lost collection or a late product
- Partner trust
- Exposure of data or harm to individuals

Mission consequence drives the score, not cost alone.

**Recovery objectives and mission criticality.** An outage becomes intolerable at the first horizon where any consequence scores 4 or more on Section 1's impact scale. That horizon sets the process's recovery objective. Its mission criticality is the worse of two ratings. The outage rating comes from the same horizon, and a process intolerable within four hours rates mission-essential if a manual fallback carries it meanwhile. The output rating comes from the most serious thing a wrong or compromised output can affect: a flight, a mission product, or only the program's own work. A system takes the most critical rating and the fastest objective of the processes that depend on it. The threat models, the IRP's severity, the AI assurance levels, and vulnerability deadlines read the rating. Only the backups read the objective, since restoring faster does nothing for a wrong output.

| Recovery objective | Intolerable outage | Recovery objectives |
|---|---|---|
| `4h` | Within 4 hours | 4-hour recovery time, 15-minute recovery point |
| `24h` | Within 24 hours | 24 hours for both |
| `7d` | Tolerable for a week | 7-day recovery time, 24-hour recovery point |

| Mission criticality | Outage | Wrong or compromised output |
|---|---|---|
| Mission-critical | Intolerable within 4 hours, with no fallback | Can affect a flight or a decision in flight |
| Mission-essential | Intolerable within 4 hours, carried by a fallback | Can corrupt a mission product or partner release |
| Mission-support | Intolerable within 24 hours | Affects only the program's own work |
| Administrative | Tolerable for a week | Affects no mission function |

The method existed in Phase 1, so backups at the 4-hour objective started on provisional objectives. The [scores](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/business-impact.yaml) give flying the aircraft and signing and releasing the 4-hour objective, collection, analysis, and partner release 24 hours, and retraining 7 days. Flying and signing rate mission-critical, the three daily processes mission-essential, and retraining mission-support. A check confirms each objective and rating follows from the scores and matches the Contingency Plan. It also confirms each landing zone segment carries the most critical rating and the fastest objective of the processes that need it. The full analysis in Phase 2 confirmed the scores with the mission leads and Fleet Operations' operations lead.

**The full analysis.** The program manager worked each process through the method with its mission owner, not its system owner. Fleet Operations' operations lead owns flying the aircraft, the chief engineer owns signing and releasing, and the intelligence mission leads own the rest. Each record names the essential functions the process supports and the systems it cannot run without. It also names the derivative dependencies owners tend to omit, such as identity, the hubs' rule base, and the security monitoring platform. Every dependency is a system in the backup coverage baseline, and a system a process cannot run without must recover at least as fast as the process. The check fails a process with no such record, a dependency the backups do not know, or a dependency slower than its process. Every score and every result held, so the objectives the program manager approved are now confirmed.

**Review.** The program manager reviews every process each year, so no rating is older than the estate it describes. An affected process is also rerun whenever one of four triggers occurs:

1. A mission lead reports a change to the mission the process supports, which no configuration process would notice.
2. An intake request adds or retires an application or AI use case the process runs on.
3. A Configuration Control Board decision changes a system the process depends on.
4. A new partner nation, payload, or operating site.

The register records each trigger, the processes it affects, and when each was rerun. A rerun that moves a process's objective or rating also reruns Recovery Objective Definition, the Contingency Plan's Section 1, and the asset criticality tags. The check fails a review older than a year, a trigger with no rerun, or a moved rating whose follow-ups are incomplete. Results are recorded as tags in Jira Service Management Assets, which set the recovery objectives and incident severity.

---

## 7. Emerging Technology Risk Assessment

*Traces to RK-1.9.1, RK-1.9.2, and RK-1.9.3.*

**The watch list.** *Traces to RK-1.9.1.* The chief engineer and the PMO ISSE keep a list of the technologies that could reach KESTREL within three years. They refresh it every six months from the program's own engineering roadmap and prototypes first, then from standards bodies, vendor roadmaps, and research publications. Each entry names its technology class and source, and why it could reach KESTREL. The classes are foundation models and agent frameworks, payload sensors, datalinks and satellite communications, and compute and hosting platforms. An entry stays on the list until it is proposed for a decision and assessed below, or it is dropped with its reason. The post-quantum transition is not listed, since it is a mandate that Post-Quantum Cryptography Readiness (`DA-3.2`) owns.

**When a technology is assessed.** A technology on the watch list is assessed once it reaches a serious adoption discussion. That means a named lead proposes it for a dated decision. The PMO ISSE assesses it, with the ML lead for an AI or ML technology and the chief engineer for one that changes the system.

**What the assessment finds.** It finds the exposures the technology would introduce and scores each under Section 1. For each, it names the controls that bear on it and whether the tailored control set already covers it. An exposure nothing covers is a gap, and the assessment names the design answer needed before fielding. The gap matters more than the score, since a gap found after purchase is a gap the program must carry. An environment where the technology cannot be fielded is recorded as a scoped exclusion with its reason.

**Where it is handed.** An AI or ML technology goes to the AI/ML Use Case Inventory, against each use case it would serve, and to the AI/ML Vendor/Model Risk Assessment. Any technology that changes the system goes to the Security Impact Analysis once it is adopted.

**Into the risk register.** Each material exposure enters the [risk register](Risk-Register) through its emerging-technology route, scored the same way. An exposure is material when it is rated Moderate or above, or left as a gap. An entry for a declined or deferred technology is closed with its reasoning rather than deleted, since the question usually returns. An entry for a gap stays open while the technology is pending or adopted.

**How it is kept.** The assessments are filed in [`emerging.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/emerging.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_emerging.py) holds each one to these rules and to its register entries. The first three assessments are notional: a new foundation model generation, Model Context Protocol servers for the two agents, and a low earth orbit satellite terminal. The steering committee declined the terminal, so its two entries are closed. The watch list is kept in the same file, and the check holds each assessment to one assessed entry on it, and only one. Its entries are notional and generic.

---

## Appendix: Reference Data and Live Registers

**Tolerance-to-Acceptance-Authority Tier Table** *(RK-1.2.2)*: Generated from the approved statement. The [Risk Acceptance Process](Risk-Acceptance-Process), Policy Exception Management, the AI/ML Governance Review Board, and the AI/ML Vendor/Model Risk Assessment read it by name.

<!-- ladder:start -->
| Residual risk | In CCSD rows 6, 8, 10, and 13 | Elsewhere |
|---|---|---|
| Very Low | The PMO ISSE, under the AO's delegation | The PMO ISSE, under the AO's delegation |
| Low | The government AO | The PMO ISSE, under the AO's delegation |
| Moderate | The government AO | The government AO |
| High | Never carried | The government AO, for up to one year |
| Very High | Never carried | Never carried |
<!-- ladder:end -->

If the entitled role is unavailable, the request waits, as Section 2 sets out.

**Threat Actor/Campaign Tracking Register** *(RK-2.2.1)*: Up to ten tracked actors and campaigns, with the new techniques mapped against KESTREL's coverage, held in the [threat landscape register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/landscape.yaml).

**Threat Landscape Assessment Reports** *(RK-2.2.3)*: Each monthly threat brief, held in Confluence and linked from the risk register.

**Business impact analysis results** *(RK-3.2.2)*: Held as tags in Jira Service Management Assets, not in this charter. The Contingency Plan's recovery objectives and the IRP's criticality read from them.

---

## Approval

| Section | Approved by | Status |
|---|---|---|
| 1. Risk Assessment Methodology | The PMO ISSE | Approved 2027-11-18, reviewed 2028-11-10 with no change |
| 2. Risk Appetite, Tolerance, and Acceptance-Authority Tiering | The AO | Approved 2028-03-01, reviewed 2028-11-14 with no change |
| 3. Threat Intelligence Program Charter | The ISSM | Pending |
| 4. Threat Landscape Monitoring and Reporting | The ISSM, reported to the steering committee | Pending |
| 5. Enterprise Remediation Ranking Model | The PMO ISSE, with the weekly forum | Approved 2028-10-18, under [CCB-2027-146](Configuration-Control-Board-Decision-Log) |
| 6. Business Impact Analysis Methodology and Impact Ratings | The program manager | Approved 2027-11-19 |
| 7. Emerging Technology Risk Assessment | The PMO ISSE, reported to the steering committee | Pending |

**Circulated To:** every team lead, the Security Team, the steering committee, the intelligence mission leads, Fleet Operations, and IT Operations.

---

## Periodic Review and Revision

Each section revises on its own trigger:

- **Risk assessment method:** each year, and when ratings cluster, a score is overturned, or the mission, categorization, or threat picture shifts
- **Risk appetite:** each year with the steering committee, and when the acceptance record shows a band routinely exceeded
- **Threat intelligence function:** each year's maturity assessment, and when a source or the analyst changes
- **Threat landscape:** each monthly brief, and the register as actors change
- **Ranking model:** each quarter, and when the risk scales, the tolerance bands, the VPMP's tiers, or the mission criticality ratings change, or when deviations keep pointing one way
- **Business impact analysis:** each year, and when a process takes on or retires a function
- **Emerging technology:** each year, and when an assessment misses an exposure that a later Security Impact Analysis finds
- **Any section:** a product substitution recorded in the Security Implementation Plan, for any product the section names
