> **Notional system.** KESTREL is fictional. This page stands in for the risk acceptance procedure in KESTREL's self-hosted Confluence, and for the accepted risks eMASS records. Its names and decisions are invented to show a completed procedure.

# KESTREL Risk Acceptance Process

This procedure sets how KESTREL decides to carry a residual risk rather than fix it, who may decide, and how each decision expires and is decided again. The accepted risks themselves live in eMASS. This page sets the rules every acceptance follows, and its register table mirrors the eMASS record.

**NIST Control Mapping:** RA-7 (partial), held through RK-1.4.

**How it is kept.** The register is [`acceptances.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml), which stands in for the eMASS record. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_acceptances.py) in the Validate infrastructure workflow holds every acceptance to this procedure and to the acceptance ladder in the [Risk Management Program Charter](Risk-Management-Program-Charter). The register table below is [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/wiki.py) from the register.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Procedure Version | 1.0.1 |
| Date | 2030-07-28 |
| Prepared By | PMO ISSE, with the ISSM |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 0.29 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-03-27 | PMO ISSE | Initial procedure, approved by the Configuration Control Board in decision CCB-2027-099. Records the first three acceptances, which clear the Confluence threat model's design gate |
| 1.0.1 | 2030-07-28 | PMO ISSE, with the ISSM | The first review, of 2030-07-21, under POAM-2030-021. No step changed, and the review noted that the re-review has no escalate outcome. Approved in CCB-2027-208 |

---

## Purpose and Scope

This procedure covers every residual risk KESTREL carries that no gate decides on its own terms. That includes risk register entries, threat model findings, hardening waivers, and any residual another outcome routes here by name. It covers the whole authorization boundary, in the cloud, the data center, the alternate site, and the fleet.

Some gates keep their own list of accepted findings, so the gate can read the list when it runs. For example, the container scanning gate reads its accepted vulnerabilities from its own exception file, one image and one CVE per entry. From this procedure's approval, each such entry is decided here and cites its acceptance by register ID, so the authority is the same wherever a risk is carried. A policy exception whose residual risk exceeds tolerance comes here, under Policy Exception Authority in the [Governance Program Charter](Governance-Program-Charter).

A weakness KESTREL will fix goes to the [Plan of Action and Milestones](Plan-of-Action-and-Milestones) instead. A finding that is fixed in part and carried in part has an entry in each. Deciding to carry a risk is not an authorization decision, which stays with the AO under the authorization record.

---

## 1. Requesting and Deciding an Acceptance

*Traces to RK-1.4.1.*

**The request.** The team that owns the affected asset requests an acceptance through Jira Service Management. The request names five things:

- The source finding and its record, such as a threat model finding, a hardening waiver, or a risk register entry
- The risk, in one sentence, and the CCSD rows whose information it affects
- The compensating measures relied on while the risk is carried, each one already in place
- What would retire the acceptance before its expiry, if anything does
- A proposed duration of one year or less

A request with no compensating measure is returned, since it asks the authority to carry the whole risk unmitigated. A request that cannot state a duration is not a risk acceptance. It goes to Policy Exception Authority if it departs from policy, or to the AO otherwise.

**Scoring.** The ISSM scores the residual risk under Section 1 of the Risk Management Program Charter, after the compensating measures. The likelihood and impact must each be backed by the evidence Section 1 requires. A Threagile severity is never carried over, since the threat model's scale is not the charter's.

**Who decides.** The rating and the affected CCSD rows set the deciding authority, from the charter's acceptance ladder. A request touching any of CCSD rows 6, 8, 10, or 13 falls in the flight safety and keys column, whatever else it touches.

1. A Very Low risk, or a Low risk outside rows 6, 8, 10, and 13, goes to the PMO ISSE, under the AO's delegation in the authorization record.
2. Any other risk the ladder carries goes to the AO.
3. A risk in a never-carried band is refused at intake. The affected function stops, or the risk is treated until it falls below that band.

The AO may decide any request, including one the PMO ISSE could decide. The deciding authority is never the team whose delivery the finding blocks. A request the PMO ISSE cannot reach goes to the AO, and a request the AO cannot reach waits, with its compensating measures in place.

**The decision.** The authority grants the request, shortens its duration, or refuses it. A refused request leaves the finding open, and its owner either fixes it through the POA&M or stops the affected function. Each decision is recorded in eMASS the day it is made, and the request links to it.

**Hardening waivers.** A deviation from a hardening benchmark that leaves residual risk is accepted here, not by the team that wants the waiver. The waiver's own record keeps the rule it departs from and the asset or image it covers. It cites the acceptance by its register ID, such as ACC-2028-001, and its source kind in the register is Hardening waiver. A check on a waiver register reads the acceptance through [`acceptances.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.py), whose `in_force` function returns the acceptance only while it is granted and unexpired. A waiver can therefore never outlive the decision behind it.

---

## 2. Recording and Tracking Expiration

*Traces to RK-1.4.2.*

**What each record holds.** Every granted acceptance is recorded in eMASS with the fields the request carried, plus four more. These are the ISSM's score, the authority that decided it, the decision date, and a mandatory expiration date. The expiration falls no more than one year after the decision, whatever the request proposed. The record references its source finding rather than restating it, so a retested finding updates one record.

**Where the source shows it.** The source record marks the finding accepted and cites the acceptance. A threat model finding's tracking entry takes the status accepted, cites the register ID as its ticket, and states the expiration as "Expiration:" followed by the date. The check fails if the two disagree, or if any threat model finding is marked accepted without a granted acceptance behind it.

**Surfacing an expiry.** The check prints a notice for each acceptance expiring within 30 days, so its owner and its authority decide it again before it lapses. An acceptance past its expiration fails the check while it is still marked granted.

**When an acceptance expires.** An expired acceptance becomes an open finding the day after its expiration. The ISSM marks it expired, reopens the source finding, and names in the register what replaced it. That is either the reopened finding or a POA&M item.

---

## 3. Periodic Re-Review

*Traces to RK-1.4.3.*

**Cadence.** The ISSM re-reviews every granted acceptance each quarter, through a recurring issue on the board, and again before each expiration. A re-review is a new decision, not a renewal. It applies today's tolerance bands, so an acceptance granted under an old band is decided against the new one.

**Who decides.** The authority entitled under today's ladder makes each re-review decision. The decision is one of three:

1. Continue, when the risk, its score, and its compensating measures are unchanged.
2. Close, when the condition has been fixed, or has become fixable. A fixable condition opens a POA&M item the same day.
3. Extend, for up to one more year from the extension, when the risk still cannot be fixed.

The second and later extensions of one acceptance go to the AO, whatever the rating. An acceptance extended repeatedly is a finding about the program rather than about the risk, so the register shows each acceptance's extension count. The charter's yearly appetite review reads that count, since a band routinely exceeded and accepted has already shifted the tolerance.

**The record.** Each re-review's date, decider, and decision go into the acceptance's eMASS record and the register. The recurring issue closes with the list of acceptances reviewed. The check fails on any granted acceptance not decided or re-reviewed within the last quarter.

---

## The Register

Generated from the register. The authority is the role that made the latest decision. A risk's rating is the ISSM's score under the charter's Section 1.

<!-- acceptances:start -->
| ID | Risk | Source | Owner | Rating | Decided by | Decided | Expires | Extensions | Last re-review | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| ACC-2028-001 | A host that reaches the Confluence shared home's private endpoint can mount the NFS share without authenticating, and read or alter attachments that hold plans and runbooks. | Threat model, TM-001 | Platform Team | Low (2 x 3) | The PMO ISSE | 2028-03-27 | 2029-06-30 | 1 | 2029-06-12, continue | Expired |
| ACC-2028-002 | Confluence's session cookie is not bound to the device that signed in, so a cookie stolen from an endpoint works from another host until the session ends. | Threat model, TM-001 | Platform Team | Low (2 x 3) | The PMO ISSE | 2028-03-27 | 2029-06-30 | 1 | 2029-06-12, continue | Expired |
| ACC-2028-003 | The DMZ gateway has no recorded containment disposition, so an analyst could quarantine it during an incident without knowing it cuts every user off from Confluence and the other applications behind it. | Threat model, TM-001 | Security Team | Moderate (2 x 4) | The government AO | 2028-03-27 | 2028-09-30 | 1 | 2028-09-30, close | Closed |
| ACC-2028-004 | A vulnerability found in PostgreSQL 15 after its end of life gets no community fix, so the automation controller's database could stay exposed until the platform upgrade. | Other, DI-2.3.3 refresh forecast | IT Operations | Low (2 x 3) | The PMO ISSE | 2028-05-12 | 2029-03-31 | 3 | 2029-03-16, close | Closed |
| ACC-2028-005 | A Windows vulnerability published after 25H2's end of support on 2028-10-11 gets no fix for the privileged access workstations, so an administrator's workstation could stay exposed until the new baseline reaches it. | Other, DI-2.3.3 refresh forecast | Platform Team | Low (2 x 3) | The PMO ISSE | 2028-10-06 | 2029-02-28 | 1 | 2029-02-26, close | Closed |
| ACC-2028-006 | The provider discloses nothing about the foundation and embedding models' training corpora, so a bias or a planted behavior in them could reach an analyst's answer or an agent's draft without KESTREL knowing its source. | Supply chain finding, AIVF-001 | ML Team | Low (2 x 3) | The PMO ISSE | 2029-03-16 | 2030-12-18 | 2 | 2030-06-25, continue | Granted |
| ACC-2029-001 | A report an adversary shaped could steer the mission-planning agent's draft toward an unintended area or route, since the agent reads untrusted reports, holds CUI, and drafts plans that can task an aircraft. | Other, ID-3.3.9 capability composition review, planning-agent | Mission Team 2 | Low (1 x 4) | The government AO | 2030-05-31 | None | 0 | None yet | Refused |
| ACC-2029-002 | Third-party code or issue text could steer the coding agent to push KESTREL source or a weakness out through a merge request, since it reads untrusted text, holds source code, and pushes to GitLab. | Other, ID-3.3.9 capability composition review, coding-agent | Platform Team | Moderate (2 x 4) | The government AO | 2030-05-31 | 2030-12-18 | 0 | 2030-08-30, continue | Granted |
| ACC-2029-003 | Eleven design weaknesses in Confluence's threat model stay open past their due dates, so the documentation platform runs with gaps in its logging, hardening, key handling, and incident response testing. | Other, POAM-2028-005, the eleven Confluence threat model findings still open | Platform Team | Low (2 x 3) | The PMO ISSE | 2029-06-26 | None | 0 | None yet | Refused |
| ACC-2029-004 | Deleted or corrupted Entra ID user objects and their authentication methods cannot be restored after the 30-day deleted-items window, so affected users wait to be re-created from the personnel feeds and re-enroll. | Other, Backup coverage strategy gap SG-003, Entra ID directory objects | Security Team | Low (2 x 3) | The PMO ISSE | 2030-01-29 | 2031-01-28 | 0 | 2030-06-25, continue | Granted |
<!-- acceptances:end -->

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, approved version 1.0 in [CCB-2027-099](Configuration-Control-Board-Decision-Log). The acceptance ladder it applies is the AO's, approved with the risk appetite statement.

**Circulated To:** the AO, the program manager, the ISSM, the ISSOs, every team lead, and the steering committee.

**Approval Date:** 2028-03-27.

---

## Periodic Review and Revision

**Review Cadence:** Annually, with the charter's review of the risk appetite statement.

**Revision Triggers:**
- A change to the acceptance ladder, the tolerance bands, or the AO's delegation
- A change to Section 1's scales
- A new gate that accepts risk under its own rules
- A finding from the SCA or an audit that an acceptance was decided outside this procedure
