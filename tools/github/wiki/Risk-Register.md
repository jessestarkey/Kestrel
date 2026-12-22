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
| Procedure Version | 1.1 |
| Date | 2028-09-29 |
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

---

## Purpose and Scope

The register holds every risk KESTREL knows of, whatever found it and wherever it sits, in the cloud, the data center, the alternate site, or the fleet. It records the risk, while the POA&M records the fix and the Risk Acceptance Process records each decision to carry a risk. The three are linked by record ID rather than copied, since the POA&M lives in eMASS. Integration of the three into one store and the leadership dashboard follow in Phase 3.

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
**Open entries by rating and age** (as of 2028-12-28):

| Rating | Under 90 days | 90 to 179 days | 180 days or more |
|---|---|---|---|
| Very High | 0 | 0 | 0 |
| High | 0 | 0 | 0 |
| Moderate | 2 | 2 | 0 |
| Low | 1 | 5 | 0 |
| Very Low | 0 | 0 | 0 |

**Open entries by owner:**

| Owner | Treating | Accepted | Escalated or open | Highest rating |
|---|---|---|---|---|
| Ingrid Solberg | 1 | 0 | 0 | Moderate |
| Jordan Ellery | 1 | 0 | 0 | Moderate |
| Kendra Voss | 1 | 0 | 0 | Low |
| Marisol Vega | 0 | 1 | 0 | Low |
| Owen Pritchard | 3 | 3 | 0 | Moderate |

**Above tolerance:**

| Entry | Rating | Tier | Held as |
|---|---|---|---|
| RISK-2028-001 | Moderate | Mission data | Treated |
| RISK-2028-003 | Moderate | Mission data | Treated |
| RISK-2028-010 | Moderate | Mission data | Treated |
| RISK-2028-011 | Moderate | Mission data | Treated |
<!-- report:end -->

---

## Appendix: The Register

<!-- register:start -->
| Entry | Risk | Source | Rating | Treatment | Owner | Links | Review date | Status |
|---|---|---|---|---|---|---|---|---|
| RISK-2028-001 | US Gov Arizona lacks the GitLab and Artifactory backups, a circuit path, and the OpenTofu state, so a loss of the primary region could not be recovered within the contingency plan's objectives | poam, POAM-2028-002 | 2 x 4, Moderate | mitigate | Owen Pritchard, Platform Team lead | POAM-2028-002 | 2029-03-31 | treating |
| RISK-2028-002 | Six cryptographic uses name no validated module, so a weak implementation could protect CUI without KESTREL knowing | poam, POAM-2028-003 | 2 x 3, Low | mitigate | Kendra Voss, ISSO, for the Security Team | POAM-2028-003 | 2029-03-31 | treating |
| RISK-2028-003 | Ten products run without a reviewed threat model, so a design flaw in any of them could reach production unexamined | poam, POAM-2028-004 | 3 x 3, Moderate | mitigate | Jordan Ellery, PMO ISSE | POAM-2028-004 | 2029-03-31 | treating |
| RISK-2028-004 | Sixteen accepted Confluence threat model findings passed their due dates with no recorded fix, so the controls they called for may still be missing | threat-model, TM-001 | 2 x 3, Low | mitigate | Owen Pritchard, Platform Team lead | POAM-2028-005 | 2029-03-31 | treating |
| RISK-2028-005 | A host that reaches the Confluence shared home's private endpoint can mount the NFS share without authenticating | architecture-risk, TM-001 stkestrelconfhomeva | 2 x 3, Low | accept | Owen Pritchard, Platform Team lead | ACC-2028-001 | 2029-02-28 | accepted |
| RISK-2028-006 | Confluence's session cookie is not bound to the device that signed in, so a stolen cookie works from another host until the session ends | architecture-risk, TM-001 entra-id | 2 x 3, Low | accept | Owen Pritchard, Platform Team lead | ACC-2028-002 | 2029-06-30 | accepted |
| RISK-2028-007 | The DMZ gateway has no recorded containment disposition, so an analyst could quarantine it without knowing it cuts every user off from the applications behind it | architecture-risk, TM-001 agw-dmz-edge | 2 x 4, Moderate | accept | Kendra Voss, ISSO, for the Security Team | ACC-2028-003 | 2028-09-30 | closed |
| RISK-2028-008 | A vulnerability found in PostgreSQL 15 after its end of life gets no community fix, so the automation controller's database could stay exposed until the upgrade | risk-acceptance, ACC-2028-004 | 2 x 3, Low | accept | Marisol Vega, IT Operations lead | ACC-2028-004 | 2029-03-31 | accepted |
| RISK-2028-009 | A Windows vulnerability published after 25H2's end of support gets no fix for the privileged access workstations, so an administrator's workstation could stay exposed until the new baseline reaches it | risk-acceptance, ACC-2028-005 | 2 x 3, Low | accept | Owen Pritchard, Platform Team lead | ACC-2028-005 | 2029-03-31 | accepted |
| RISK-2028-010 | An injection technique found against one use case on the shared foundation model deployment could succeed against the other three, since each use case's suite tests only its own content path | ai-threat-assessment, AIA-2028-001 | 3 x 4, Moderate | mitigate | Ingrid Solberg, ML Team lead | POAM-2028-006 | 2029-03-31 | treating |
| RISK-2028-011 | Live confirmations under four board conditions have missed three dates, so a component could reach test traffic or the authorization package with a setting never shown to work as designed | continuous-monitoring, GV-1.5.3 2028-11 review, CCB-2027-103, CCB-2027-116, and CCB-2027-117 | 3 x 3, Moderate | avoid | Owen Pritchard, Platform Team lead | None | 2029-02-28 | treating |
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
