> **Notional system.** KESTREL is fictional. This page stands in for KESTREL's Privacy Impact Assessment on DD Form 2930, kept in its self-hosted Confluence with the signed form. Its names, identifiers, and decisions are invented to show a completed assessment.

# KESTREL Privacy Impact Assessment

This assessment records what personal information KESTREL processes, under what authority, for what purposes, and with what risks and mitigations. It is recorded on DD Form 2930 and approved by the DoD component privacy office. It carries out the Privacy Impact Assessments design in the [Compliance](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/13-compliance.md) section of the SADD, beneath the [Privacy Program Charter and Policy](Privacy-Program-Charter-and-Policy).

**NIST Control Mapping:** RA-8 (partial), PT-2 (partial), PT-3 (partial), PT-5 (full), PT-5(2) (full), and PT-7 (full), held through CO-4.2. Privacy Requirements Definition holds the machine learning slice of RA-8, PT-2, and PT-3.

**How it is kept.** The assessment's content is kept in [`tools/privacy/pia.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/pia.yaml), and the tables below are [generated](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/wiki.py) from it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check.py) in the Validate infrastructure workflow holds the file to the CCSD's information types, the DMP's retention schedule, the privacy charter, the intake paths, and the Security Impact Analysis intake.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| Assessment Version | 1.0 |
| Date | 2028-06-12 |
| Prepared By | Privacy officer, with program legal counsel and the data stewards |
| Reviewed By | ISSM Marcus Oyelaran, for the security controls the mitigations rely on |
| Approved By | The DoD component privacy office, on DD Form 2930 (Notional) |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.0 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-06-12 | Privacy officer | Initial assessment, approved by the component privacy office and recorded in decision [CCB-2027-115](Configuration-Control-Board-Decision-Log). Covers the five collections, their risks, and their notices (CO-4.2.1 to CO-4.2.4) |

---

## 1. Trigger Criteria and Intake

*Traces to CO-4.2.1.*

An assessment is required, or this one is revisited, when any of these occurs. The criteria are written against the collection rather than the system, because an unassessed collection is usually an addition to a system already fielded.

<!-- triggers:start -->
| Criterion | When it applies |
|---|---|
| `new-system` | Developing or procuring a system, service, or store that will process personal information |
| `new-collection` | Starting a new collection of personal information, including a new data element, source, or recipient on an existing system |
| `new-sensor` | Fielding a new sensor or payload that can capture people |
| `ai-use-case` | A new AI use case that reads data holding people, which goes to Privacy Requirements Definition instead |
| `partner-release` | A new release to a partner that could carry personal information |
| `retrieval-by-person` | Any change that would retrieve imagery or records by a person's identifier where they were not retrieved that way before |
| `purpose-or-retention` | A new purpose for information already held, or a change to its retention period |
<!-- triggers:end -->

**Intake.** No criterion relies on a team reporting itself. Each intake path below is wired into a process every change already passes through, and routes the triggered assessment to the privacy officer. When a system starts processing personal information, the privacy officer tags it in Jira Service Management Assets, which is the program's inventory of systems that process personal information. Machine learning use cases go to Privacy Requirements Definition instead of this assessment.

<!-- intake:start -->
| Intake path | Process | How it is wired |
|---|---|---|
| `application-intake` | Application Intake (AP-1.2) | infra/jira/intake.yaml routes a request answering Personal information to CO-4.2.1 |
| `ai-use-case-intake` | AI Use Case Intake and Onboarding (AI-1.1) | infra/jira/intake.yaml's AI review opens Privacy Requirements Definition on approval |
| `change-control` | Asset Lifecycle Change Control (DI-2.2), through the Security Impact Analysis intake | infra/pipeline/scripts/sia_classification.yaml's privacy element refers the change to the privacy officer |
<!-- intake:end -->

---

## 2. Assessment Findings

*Traces to CO-4.2.2.*

**Authority.** KESTREL processes personal information under these authorities. Program legal counsel's written finding confirms that they cover each collection below (Notional).

<!-- authority:start -->
- 5 U.S.C. 301
- 10 U.S.C. 113
- 44 U.S.C. 3554
<!-- authority:end -->

**Collections.** KESTREL processes five collections of personal information, and no others. Retention comes from the DMP's schedule, and the assessment repeats the DMP's value rather than setting its own.

<!-- collections:start -->
| Collection | CCSD row | Elements | Sources | Purpose | Retrieved by identifier | System of records notice | Shared with | Kept for, per the DMP |
|---|---|---|---|---|---|---|---|---|
| User account records | 15 | DoD ID number, name, organization, team, organizational email address, personnel category, citizenship, CAC certificate, training completions, the coding agent's user notes from Phase 3 | The person's own organization's personnel system, The person's CAC | To create, mark, and manage each person's account | Yes | The DoD-wide system of records notice for user account and access records, named by the component privacy office (notional) | Entra ID and the program's other identity systems inside the boundary | 6 years after the account is terminated |
| Partner credential records | 15 | name, nation, sponsor, ECA or partner certificate | The partner nation's or vendor's sponsor | To admit partner and vendor users under their sponsors | Yes | The DoD-wide system of records notice for user account and access records, named by the component privacy office (notional) | None outside the boundary | 6 years after the account is terminated |
| Service desk records | 18 | requester name, organization, work contact, request content | The person, IT Operations | To support users and record access requests and approvals | Yes | The DoD-wide system of records notice for user account and access records, named by the component privacy office (notional) | None outside the boundary | 3 years after the ticket closes |
| User identifiers in security telemetry | 14 | account name, source address, action, object, result | Every KESTREL segment's logs | To attribute actions for security monitoring and investigation | Yes | The DoD-wide system of records notice for user account and access records, named by the component privacy office (notional) | The cyber defense service provider, under its service agreement | 30 months, 12 searchable and 18 archived |
| Incidental imagery of people | 1 | images of people captured incidentally in sensor collection | Aircraft sensor payloads | None. KESTREL does not seek it, and it appears only because it is in raw collection | No | None, since imagery is never retrieved by a personal identifier and forms no system of records | None. People are blurred or cropped before a partner release | 5 years after collection |
<!-- collections:end -->

**Risks and mitigations.** Each risk below has a mitigation in place or designed. None is accepted unmitigated, so no risk acceptance or POA&M item arises from this version.

<!-- risks:start -->
| Risk | Collection | Mitigation |
|---|---|---|
| Incidental imagery could be indexed or searched by person, creating an unnoticed system of records | Incidental imagery of people | The DMP's minimization rule bars indexing by person, and any change that would retrieve imagery by person triggers a reassessment and a CCSD revision |
| A model trained on collection could learn to identify individuals | Incidental imagery of people | Privacy Requirements Definition bars training any model to identify individuals, and lifting the bar needs the AI/ML Governance Review Board, a revised assessment, and a CCSD revision |
| Account and service desk records could gather more than the purpose needs, such as a Social Security number or home address | User account records | The DMP's minimization rules list what is collected, and the personnel feeds carry only the agreed fields |
| Security telemetry could be used to monitor people for purposes other than security | User identifiers in security telemetry | The logon banner states the monitoring purpose, and only the Security Team and the CSSP read the telemetry, under the AMP's entitlements |
| Free text in tickets could carry personal information beyond the requester's work identity | Service desk records | The DMP's minimization rule bars it, and the service desk curriculum teaches staff to redact it |
| Records could be kept past their retention period | User account records | The DMP's retention schedule sets each period and disposition method |
<!-- risks:end -->

---

## 3. Periodic Review and Reassessment on System Change

*Traces to CO-4.2.3.*

Every change the Security Impact Analysis intake classifies as touching its privacy element goes to the privacy officer, who screens it. The screening decides one of three outcomes: no change, an update to this assessment, or a new determination through Section 1 when a new purpose no longer fits the authority. The privacy officer also works through every collection each year, alongside the privacy charter's review, so that no collection omits processing that has started or describes processing that has stopped.

<!-- reassessment:start -->
| SIA record | Change | Decision | Result |
|---|---|---|---|
| [SIA-2026-0001](SIA-2026-0001-Coding-Agent-Memory) | Persistent memory for the coding agent, whose user notes carry a developer's identity and preferences | Update | The user notes are an account record kept in one more store, retrieved by the developer's identity, so the assessment covers them under the accounts collection before the change is fielded in Phase 3 |
<!-- reassessment:end -->

---

## 4. Privacy Notices and Privacy Act Statements

*Traces to CO-4.2.4.*

Each point where KESTREL collects personal information gives notice there. Wherever the information is retrieved from a system of records, the notice is a Privacy Act statement giving the four elements 5 U.S.C. 552a(e)(3) requires. Those are the authority, the principal purpose, the routine uses, and whether disclosure is voluntary, with the effect of not providing it. Each statement is drawn from the collection's findings in Section 2, so the statement and the assessment cannot disagree. A new point of collection found by reassessment gets its notice before it goes live.

<!-- notices:start -->
| Point of collection | Collections | Notice |
|---|---|---|
| The Account Enrollment request in Jira Service Management, on the form where the request is entered | User account records | **Authority:** 5 U.S.C. 301, 10 U.S.C. 113, and 44 U.S.C. 3554. **Principal purpose:** To create, mark, and manage each person's account. **Routine uses:** The DoD Blanket Routine Uses and the routine uses published in the system of records notice the component privacy office names (notional). **Disclosure:** Voluntary, though without it no KESTREL account can be created. |
| The sponsor's request form for a vendor account in Jira Service Management, and from Phase 3 for a partner account | Partner credential records | **Authority:** 5 U.S.C. 301, 10 U.S.C. 113, and 44 U.S.C. 3554. **Principal purpose:** To admit partner and vendor users under their sponsors. **Routine uses:** The DoD Blanket Routine Uses and the routine uses published in the system of records notice the component privacy office names (notional). **Disclosure:** Voluntary, though without it no KESTREL account can be created. |
| The service desk portal's request screen | Service desk records | **Authority:** 5 U.S.C. 301, 10 U.S.C. 113, and 44 U.S.C. 3554. **Principal purpose:** To support users and record access requests and approvals. **Routine uses:** The DoD Blanket Routine Uses and the routine uses published in the system of records notice the component privacy office names (notional). **Disclosure:** Voluntary, though without it the request cannot be worked. |
| The DoD logon banner at every sign-in, which states that activity is monitored | User identifiers in security telemetry | Notice, not a Privacy Act statement. Purpose: To attribute actions for security monitoring and investigation. |
<!-- notices:end -->

---

## Approval

**Approved By:** The DoD component privacy office reviewed and signed DD Form 2930 for version 1.0, as recorded in the [delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/CO/CO-4/CO-4.2/CO-4.2.1/delivery-component-privacy-office.md) (Notional). The program manager signed as the official accountable for KESTREL's privacy risk.

**Approval Date:** 2028-06-12.

**Stored In:** KESTREL's Confluence, in the governance space, with the signed form. The component privacy office holds its own copy.

---

## Periodic Review and Revision

**Review Cadence:** Every 12 months, alongside the privacy charter's review, and on every screening that decides an update.

**Revision Triggers:**
- Any trigger in Section 1
- A screening under Section 3 that decides an update
- A change to the system of records notice the component privacy office names
- A product substitution recorded in the Security Implementation Plan, for any product this document names
