> **Notional system.** KESTREL is fictional. This page stands in for the risk register procedure in KESTREL's self-hosted Confluence, and for the register's Jira project. Its names and decisions are invented to show a completed procedure.

# KESTREL Risk Register

This procedure sets how KESTREL receives every risk into one register, assigns it to a named owner, keeps its status current, and reviews the register as a whole. The register lives in a Jira project. This page sets the rules every entry follows, and its tables mirror the register. Risks are scored under Section 1 of the [Risk Management Program Charter](Risk-Management-Program-Charter), and their tolerance comes from its Section 2.

**NIST Control Mapping:** RA-3 (partial) and PM-6 (partial), held through RK-1.3.

**How it is kept.** The register is [`register.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml), which stands in for the Jira export. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_register.py) in the Validate infrastructure workflow holds every entry to this procedure, and the [report](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register_report.py) writes the tables below from the register.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Procedure Version | 1.2 |
| Date | 2029-02-17 |
| Prepared By | Marcus Oyelaran, ISSM |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.2 |
| Classification / Handling | CUI |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2028-09-28 | KESTREL ISSM | Initial procedure for Configuration Control Board review |
| 1.0 | 2028-09-29 | KESTREL ISSM | Approved by the board |
| 1.1 | 2028-09-29 | KESTREL ISSM | A design risk from a threat model carries an architecture block, replacing the separate architecture risk register |
| 1.2 | 2029-02-17 | KESTREL ISSM | Added the links to the POA&M and SCTM in Section 4 and the risk posture dashboard in Section 5 |

---

## Purpose and Scope

The register holds every risk KESTREL knows of, whatever found it and wherever it sits, in the cloud, the data center, the alternate site, or the fleet. It records the risk, while the POA&M records the fix and the Risk Acceptance Process records each decision to carry a risk. The three are linked by record ID rather than copied, since the POA&M lives in eMASS. Section 4 sets how those links generate every other view, and Section 5 the dashboard leadership reads.

---

## 1. Structure and Intake

*Traces to RK-1.3.1.*

**What every entry carries.** An entry names the risk in one sentence and the source record it came from. It also carries the SCTM controls the risk bears on, the CCSD rows at risk, the likelihood, impact, and rating under the charter's Section 1, and a treatment. The treatment is one of the four responses in NIST SP 800-30 and SP 800-39: mitigate, accept, avoid, or transfer. Finally, each entry carries a named owner, a review date, a status, and the owner's dated status updates. A design risk from a threat model also carries an architecture block: the model, its finding, the affected component, the disposition, and the compensating measures (`AP-5.1`).

**The states.** An entry is open until its treatment is chosen. A mitigated or avoided risk is then treating, an accepted one is accepted, and a transferred one is escalated. An entry is closed once its treatment completes or the risk no longer exists, and a closed entry is never deleted.

**The links.** A mitigated risk links to the POA&M items that answer it. An accepted risk links to its granted acceptance and carries the same score, so the register and the acceptance never disagree.

**Intake.** Each source that finds risk has a named route into the register, so a risk reaches it whoever notices it first. The routes are threat models, the design risks threat models accept, STIG Risk Tracking, penetration tests, and the SAR. Continuous monitoring, AI certification acceptances, supply chain assessments, emerging technology assessments, and the monthly threat brief have routes too. The POA&M and the Risk Acceptance Process feed the register as well. The ISSM deduplicates at intake: a risk whose source record is already on the register updates that entry rather than opening a second.

---

## 2. Ownership and Status

*Traces to RK-1.3.2.*

**A named owner.** Every entry is assigned to one person accountable for its treatment, never to a team. The owner is usually the lead of the team that owns the affected asset.

**Status from the owner.** The owner keeps the entry's status current and records each change with its date. The check fails when anyone else records an update, or when an open entry has gone 35 days without one. Status kept by the security organization on everyone's behalf goes stale between reviews, so the ISSM does not sweep the register.

**Risks KESTREL cannot own.** A supplier weakness or a weakness in an inherited common control is escalated rather than assigned to whoever is nearest. The entry records where it went, such as the provider or the authority that owns the control, and the record that carries it there.

---

## 3. Periodic Review and Reporting

*Traces to RK-1.3.3.*

**The review.** The ISSM works the register each quarter with every open entry's owner present. The review re-scores entries whose circumstances changed and closes those whose treatment completed. An entry nobody intends to treat goes to the Risk Acceptance Process rather than staying open. A decision the review cannot settle is escalated through Governance Decision/Action Item Tracking, under the steering committee. The first review falls by 2029-03-31, and each later one within three months of the last.

**The report.** Each review reports the population's shape to the steering committee and the ISSM, rather than a list of open entries. The steering committee also sees the report at each monthly meeting. The report shows aging by rating band, the load on each owner, and every entry above its tolerance tier's carried bands with how it is held.

<!-- report:start -->
**Open entries by rating and age** (as of 2030-05-31):

| Rating | Under 90 days | 90 to 179 days | 180 days or more |
|---|---|---|---|
| Very High | 0 | 0 | 0 |
| High | 1 | 0 | 0 |
| Moderate | 6 | 0 | 7 |
| Low | 5 | 0 | 3 |
| Very Low | 0 | 0 | 0 |

**Open entries by owner:**

| Owner | Treating | Accepted | Escalated or open | Highest rating |
|---|---|---|---|---|
| Ingrid Solberg | 4 | 0 | 0 | Moderate |
| Jordan Ellery | 1 | 0 | 0 | Moderate |
| Kendra Voss | 1 | 0 | 0 | Low |
| Marcus Oyelaran | 6 | 0 | 0 | High |
| Owen Pritchard | 8 | 0 | 0 | Moderate |
| Ruth Castellanos | 2 | 0 | 0 | Moderate |

**Above tolerance:**

| Entry | Rating | Tier | Held as |
|---|---|---|---|
| RISK-2028-001 | Moderate | Mission data | Treated |
| RISK-2028-003 | Moderate | Mission data | Treated |
| RISK-2028-010 | Moderate | Mission data | Treated |
| RISK-2028-011 | Moderate | Mission data | Treated |
| RISK-2029-101 | Moderate | Mission data | Treated |
| RISK-2029-102 | Moderate | Mission data | Treated |
| RISK-2029-103 | Moderate | Mission data | Treated |
| RISK-2030-001 | Moderate | Flight safety and keys | Treated |
| RISK-2030-002 | Moderate | Flight safety and keys | Treated |
| RISK-2030-003 | Moderate | Flight safety and keys | Treated |
| RISK-2030-008 | Moderate | Mission data | Treated |
| RISK-2030-011 | High | Flight safety and keys | Treated |
| RISK-2030-012 | Moderate | Flight safety and keys | Treated |
| RISK-2030-013 | Moderate | Mission data | Treated |
<!-- report:end -->

## 4. Integration with the POA&M and the SCTM

*Traces to RK-1.3.4.*

**One link, kept once.** A risk, the remediation that answers it, and the control it bears on are each kept in one place. The risk lives in the register, the remediation in the POA&M, and the control in the SCTM. The link between a risk and its POA&M items is held only on the register entry, so nothing is synchronized between copies. Every other view is generated from that link. The POA&M page and the OSCAL POA&M in the authorization package show each item's register entry, and the table below shows each control's open risks and items beside its SCTM status.

**What the links must show.** The [links check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/links.py) holds the three stores to five rules. First, every control a risk or an item names is in the SCTM. Second, a risk lists every control its linked items fix, so the register never understates what a risk bears on. Third, no item is linked from two open risks. Fourth, every open authorization condition that rests on an item has an open risk linked to that item. Fifth, a risk still treating once all its items are complete must be re-scored or closed at the owner's next update.

**Why links rather than one database.** On one hand, a single tool holding all three would remove the links entirely. On the other hand, the POA&M must stay in eMASS for the AO, and the SCTM must stay in OSCAL for the package. KESTREL therefore keeps each record where its authority needs it and generates the cross-views, which is the same result without a second copy to drift.

<!-- risk-controls:start -->
| Control | SCTM designation and status | Open risks | Open POA&M items |
|---|---|---|---|
| AC-3 | System-Specific, implemented | RISK-2028-005, RISK-2029-101 | POAM-2029-001 |
| AC-6 | System-Specific, implemented | RISK-2029-101, RISK-2029-103 | POAM-2030-029, POAM-2030-032 |
| AC-6(5) | System-Specific, implemented | None | POAM-2030-032 |
| CA-1 | System-Specific, implemented | None | POAM-2030-019, POAM-2030-020, POAM-2030-021 |
| CA-2 | System-Specific, partially implemented | RISK-2030-008, RISK-2030-011 | POAM-2030-010 |
| CA-2(2) | System-Specific, partially implemented | RISK-2030-001 | POAM-2030-001 |
| CA-5 | System-Specific, implemented | RISK-2030-003, RISK-2030-012 | POAM-2030-028 |
| CA-6 | System-Specific, implemented | None | POAM-2030-025 |
| CA-7 | System-Specific, implemented | RISK-2028-011 | POAM-2030-018 |
| CA-8 | System-Specific, partially implemented | RISK-2030-001, RISK-2030-011 | POAM-2030-001 |
| CA-8(1) | System-Specific, partially implemented | RISK-2030-001 | POAM-2030-001, POAM-2030-026 |
| CM-3 | System-Specific, implemented | RISK-2028-011 | None |
| CM-4(2) | System-Specific, implemented | RISK-2028-011, RISK-2030-011 | POAM-2030-005, POAM-2030-006 |
| CM-6 | System-Specific, implemented | RISK-2030-009 | POAM-2030-023 |
| CM-7 | System-Specific, implemented | RISK-2029-102 | None |
| CP-10 | System-Specific, implemented | RISK-2028-001, RISK-2030-004 | POAM-2028-002 |
| CP-7 | System-Specific, implemented | RISK-2028-001 | POAM-2028-002 |
| CP-9 | System-Specific, implemented | RISK-2030-004 | None |
| IA-2 | System-Specific, implemented | RISK-2028-006 | None |
| IA-3 | System-Specific, implemented | RISK-2028-005 | POAM-2029-001 |
| IA-5 | System-Specific, implemented | RISK-2029-103 | None |
| PL-1 | System-Specific, implemented | None | POAM-2030-019, POAM-2030-020, POAM-2030-021, POAM-2030-022 |
| PL-2 | System-Specific, implemented | RISK-2030-006, RISK-2030-011 | POAM-2030-008, POAM-2030-030 |
| PM-14 | System-Specific, partially implemented | RISK-2030-007 | POAM-2030-009 |
| RA-3 | System-Specific, partially implemented | RISK-2028-003, RISK-2028-004, RISK-2028-010 | POAM-2028-004, POAM-2028-005 |
| RA-5 | System-Specific, implemented | None | POAM-2030-023 |
| RA-9 | System-Specific, implemented | RISK-2030-002, RISK-2030-012 | POAM-2030-002 |
| SA-11 | System-Specific, implemented | RISK-2028-010, RISK-2030-002, RISK-2030-003, RISK-2030-012 | POAM-2030-002, POAM-2030-013, POAM-2030-014, POAM-2030-015, POAM-2030-016 |
| SA-15 | System-Specific, partially implemented | RISK-2028-003, RISK-2028-004 | POAM-2028-004, POAM-2028-005 |
| SC-23 | System-Specific, implemented | RISK-2028-006, RISK-2030-013 | POAM-2029-002, POAM-2030-027 |
| SI-10 | System-Specific, implemented | RISK-2029-102, RISK-2030-003 | POAM-2030-015, POAM-2030-016, POAM-2030-017 |
| SI-2 | System-Specific, implemented | RISK-2030-005 | POAM-2030-007 |
| SI-5 | System-Specific, implemented | None | POAM-2030-024 |
<!-- risk-controls:end -->

---

## 5. Risk Posture Dashboard

*Traces to RK-1.3.5.*

**What it shows.** The [risk posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/risk-posture.yaml) in Splunk shows three things. First, it shows the open register by rating band and by owner. Second, it shows each open POA&M item against its next milestone date, with the days left or overdue. Third, its threshold breach panel lists every entry above its tolerance tier's carried bands, held as treated, accepted, or neither. That panel matters most, since an entry above tolerance and held as neither is a decision nobody has made.

**Where it reads from.** It reads lookups rendered from the register and the POA&M on every change, never an export assembled before a meeting. The tolerance tier and the breach flag come from the same rules the report above uses, so the dashboard and this page cannot disagree. It feeds the leadership posture dashboard's risk panels rather than repeating them, and only Splunk's administrators and the Security Team's and the CSSP's readers may open it.

---

## Appendix: The Register

<!-- register:start -->
| Entry | Risk | Source | Rating | Treatment | Owner | Links | Review date | Status |
|---|---|---|---|---|---|---|---|---|
| RISK-2028-001 | US Gov Arizona lacks the GitLab and Artifactory backups, a circuit path, and the OpenTofu state, so a loss of the primary region could not be recovered within the contingency plan's objectives | poam, POAM-2028-002 | 2 x 4, Moderate | mitigate | Owen Pritchard, Platform Team lead | POAM-2028-002 | 2030-06-30 | treating |
| RISK-2028-002 | Six cryptographic uses name no validated module, so a weak implementation could protect CUI without KESTREL knowing | poam, POAM-2028-003 | 2 x 3, Low | mitigate | Kendra Voss, ISSO, for the Security Team | POAM-2028-003 | 2029-03-31 | closed |
| RISK-2028-003 | Ten products run without a reviewed threat model, so a design flaw in any of them could reach production unexamined | poam, POAM-2028-004 | 3 x 3, Moderate | mitigate | Jordan Ellery, PMO ISSE | POAM-2028-004 | 2030-06-30 | treating |
| RISK-2028-004 | Eighteen accepted Confluence threat model findings passed their due dates with no recorded fix, so the controls they called for may still be missing | threat-model, TM-001 | 2 x 3, Low | mitigate | Owen Pritchard, Platform Team lead | POAM-2028-005 | 2030-06-30 | treating |
| RISK-2028-005 | A host that reaches the Confluence shared home's private endpoint can mount the NFS share without authenticating | architecture-risk, TM-001 stkestrelconfhomeva | 2 x 3, Low | mitigate | Owen Pritchard, Platform Team lead | POAM-2029-001 | 2030-06-30 | treating |
| RISK-2028-006 | Confluence's session cookie is not bound to the device that signed in, so a stolen cookie works from another host until the session ends | architecture-risk, TM-001 entra-id | 2 x 3, Low | mitigate | Owen Pritchard, Platform Team lead | POAM-2029-002 | 2030-06-30 | treating |
| RISK-2028-007 | The DMZ gateway has no recorded containment disposition, so an analyst could quarantine it without knowing it cuts every user off from the applications behind it | architecture-risk, TM-001 agw-dmz-edge | 2 x 4, Moderate | accept | Kendra Voss, ISSO, for the Security Team | ACC-2028-003 | 2028-09-30 | closed |
| RISK-2028-008 | A vulnerability found in PostgreSQL 15 after its end of life gets no community fix, so the automation controller's database could stay exposed until the upgrade | risk-acceptance, ACC-2028-004 | 2 x 3, Low | accept | Marisol Vega, IT Operations lead | ACC-2028-004 | 2029-03-31 | closed |
| RISK-2028-009 | A Windows vulnerability published after 25H2's end of support gets no fix for the privileged access workstations, so an administrator's workstation could stay exposed until the new baseline reaches it | risk-acceptance, ACC-2028-005 | 2 x 3, Low | accept | Owen Pritchard, Platform Team lead | ACC-2028-005 | 2029-03-31 | closed |
| RISK-2028-010 | An injection technique found against one use case on the shared foundation model deployment could succeed against the other three, since each use case's suite tests only its own content path | ai-threat-assessment, AIA-2028-001 | 3 x 4, Moderate | mitigate | Ingrid Solberg, ML Team lead | POAM-2028-006 | 2030-06-30 | treating |
| RISK-2028-011 | Live confirmations under four board conditions have missed three dates, so a component could reach test traffic or the authorization package with a setting never shown to work as designed | continuous-monitoring, GV-1.5.3 2028-11 review, CCB-2027-103, CCB-2027-116, and CCB-2027-117 | 3 x 3, Moderate | mitigate | Owen Pritchard, Platform Team lead | POAM-2030-005, POAM-2030-006 | 2030-06-30 | treating |
| RISK-2029-101 | The next foundation model generation can batch tool calls, which the mission-planning agent's approval gate checks only one at a time, so an unapproved call could ride in a batch | emerging-technology, ETA-2029-001 E2 | 3 x 4, Moderate | avoid | Ingrid Solberg, ML Team lead | None | 2030-06-30 | treating |
| RISK-2029-102 | A Model Context Protocol server's tool descriptions reach the model as trusted text, so a changed description could steer an agent toward a tool or argument nobody approved | emerging-technology, ETA-2029-002 E1 | 3 x 4, Moderate | avoid | Ruth Castellanos, Chief engineer | None | 2030-06-30 | treating |
| RISK-2029-103 | A Model Context Protocol server holding the agent's token for every tool would let one compromised server reach systems no single tool needs | emerging-technology, ETA-2029-002 E2 | 2 x 4, Moderate | avoid | Ruth Castellanos, Chief engineer | None | 2030-06-30 | treating |
| RISK-2029-104 | Command traffic over a commercial low earth orbit terminal would cross a ground segment outside DoD control | emerging-technology, ETA-2029-003 E1 | 2 x 5, Moderate | avoid | Ruth Castellanos, Chief engineer | None | 2029-06-30 | closed |
| RISK-2029-105 | A commercial low earth orbit terminal whose provider updates its firmware over the air would put aircraft equipment outside KESTREL's configuration control | emerging-technology, ETA-2029-003 E2 | 3 x 5, High | avoid | Ruth Castellanos, Chief engineer | None | 2029-06-30 | closed |
| RISK-2030-001 | Exploitable paths to Tier 0, the pipeline signing path, and the ground segment could exist that no penetration tester has tried | assessment, SAR-2029-01 SAR-2030-001, scored in RAR-2029-01 | 2 x 5, Moderate | mitigate | Marcus Oyelaran, ISSM | POAM-2030-001 | 2030-06-30 | treating |
| RISK-2030-002 | An AI model's behavior under evasion, poisoning, or injection is untested, so a use case could reach operational use without evidence it is safe to field | assessment, SAR-2029-01 SAR-2030-002, scored in RAR-2029-01 | 2 x 5, Moderate | mitigate | Ingrid Solberg, ML Team lead | POAM-2030-002 | 2030-06-30 | treating |
| RISK-2030-003 | Open jailbreak and injection findings, among them a multi-turn route that left the approved area, could let planted text steer a plan an operator then approves | assessment, SAR-2029-01 SAR-2030-003, scored in RAR-2029-01 | 2 x 5, Moderate | mitigate | Marcus Oyelaran, ISSM | POAM-2030-003, POAM-2030-013, POAM-2030-014, POAM-2030-015, POAM-2030-016, POAM-2030-017 | 2030-06-30 | treating |
| RISK-2030-004 | The source repository, the artifact registry, the mission data lake, and nine other systems have no restorable copy, so corruption or deletion could stop every rebuild and release | assessment, SAR-2029-01 SAR-2030-004, scored in RAR-2029-01 with AGG-3 | 1 x 4, Low | mitigate | Owen Pritchard, Platform Team lead | POAM-2030-004 | 2030-06-30 | treating |
| RISK-2030-005 | A known station software fix with an unrecorded load could leave the spare ground control station and the simulator running a flawed baseline | assessment, SAR-2029-01 SAR-2030-006, scored in RAR-2029-01 | 2 x 3, Low | mitigate | Kendra Voss, ISSO, for Fleet Operations | POAM-2030-007 | 2030-06-30 | treating |
| RISK-2030-006 | The SCTM overstates what runs, so an authorization decision could rest on a status the operating record does not support | assessment, SAR-2029-01 SAR-2030-007, scored in RAR-2029-01 | 2 x 2, Low | mitigate | Marcus Oyelaran, ISSM | POAM-2030-008 | 2030-06-30 | treating |
| RISK-2030-007 | With no internal audit, practice could drift from the governing plans with no independent check finding it | assessment, SAR-2029-01 SAR-2030-008, scored in RAR-2029-01 | 2 x 2, Low | mitigate | Marcus Oyelaran, ISSM | POAM-2030-009 | 2030-06-30 | treating |
| RISK-2030-008 | Controls left unassessed for two quarters and more could decay with no assessor seeing it | assessment, SAR-2029-01 SAR-2030-009, scored in RAR-2029-01 | 3 x 3, Moderate | mitigate | Marcus Oyelaran, ISSM | POAM-2030-010 | 2030-06-30 | treating |
| RISK-2030-009 | A quarter with no node benchmark could let AKS nodes drift from the CIS AKS Benchmark unseen | assessment, SAR-2029-01 SAR-2030-010, scored in RAR-2029-01 | 2 x 3, Low | mitigate | Owen Pritchard, Platform Team lead | POAM-2030-011 | 2030-06-30 | treating |
| RISK-2030-010 | An unauthorized setting change outside the AI and endpoint estates has no system-wide owner to respond to it | assessment, SAR-2029-01 SAR-2030-011, scored in RAR-2029-01 | 2 x 3, Low | mitigate | Jordan Ellery, PMO ISSE | POAM-2030-012 | 2030-06-30 | closed |
| RISK-2030-011 | Nobody has shown that the controls built as code work on the live system, including those around the release signing path and the ground segment, which TA-01 targets | assessment, RAR-2029-01 AGG-1, from SAR-2030-001, SAR-2030-005, SAR-2030-007, and SAR-2030-009 | 3 x 5, High | avoid | Marcus Oyelaran, ISSM | None | 2030-06-30 | treating |
| RISK-2030-012 | AI use cases are not shown safe to field, with no robustness result, open T&E findings, an undetected answer-changing injection, and two agents waiting on AO acceptances | assessment, RAR-2029-01 AGG-2, from SAR-2030-002, SAR-2030-003, RISK-2028-010, and observation O-3 | 2 x 5, Moderate | avoid | Ingrid Solberg, ML Team lead | None | 2030-06-30 | treating |
| RISK-2030-013 | A session cookie copied from a user's VDI browser replays from another host in seven applications. A foothold on one VDI session could then act as that user in the pipeline and the documentation platform for up to eight hours | penetration-test, TPF-2030-001, PT-ASR-2030-01, reported in ASR-2030-01-F04 | 3 x 3, Moderate | mitigate | Owen Pritchard, Platform Team lead | POAM-2030-027 | 2030-10-31 | treating |
<!-- register:end -->

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, in [CCB-2027-141](Configuration-Control-Board-Decision-Log). Version 1.1 was approved in CCB-2027-142.

**Approval Date:** 2028-09-29.

**Circulated To:** every risk owner, the Security Team, the PMO ISSE, the program manager, and the steering committee.

**Stored In:** KESTREL's Confluence, in the governance space. The register itself is the Jira project.

**Modification Rights:** Only the ISSM edits this page. Owners edit their own entries in the register.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor, alongside the charter's review of the method in its Section 1.

**Revision Triggers:**

- A change to the charter's scales, bands, or tolerance tiers
- A new source of risk that needs its own intake route
- Integration of the register with the POA&M and the SCTM in Phase 3
