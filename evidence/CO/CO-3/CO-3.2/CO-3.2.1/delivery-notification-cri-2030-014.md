# Cyber Readiness Inspection Notification: KESTREL, CRI-2030-014

> **Notional system.** KESTREL is fictional. This record shows what a cyber readiness inspection notification holds.

| Field | Value |
|---|---|
| Inspection | CRI-2030-014 (notional) |
| Date of notice | 2030-02-11 |
| From | A notional cyber readiness inspection team acting under JFHQ-DODIN direction |
| Team lead | Lt Col Adaeze Brennan, inspection team lead (notional) |
| Deputy lead | Mr. Callum Ostrowski, technical lead (notional) |
| To | Dana Whitfield, KESTREL program manager |
| Copy | Marcus Oyelaran, ISSM, and the government AO |
| On-site period | 2030-04-15 to 2030-04-19 |
| Out-brief | 2030-04-19 |
| Report | On or before 2030-05-31 |

## 1. Who We Are

We are a notional inspection team that assesses the cyber readiness of systems connected to the DODIN. We act under JFHQ-DODIN direction and report our results to the directing office and to the system's authorizing official. Nothing in this notice speaks for any real organization.

We chose this inspection over the other external reviews KESTREL's records name. JFHQ-DODIN fits best, since its readiness inspections test a DODIN-connected system's configuration, vulnerability, and CSSP posture, while the other bodies audit spending, contracts, or the performer's laptops.

## 2. Authority

This inspection is conducted under the readiness inspection authority JFHQ-DODIN holds over DODIN-connected systems. KESTREL connects to the DODIN through the cloud access point, which DISA approved under CCB-2027-113. It also sends its telemetry to a CSSP over flow F11 and receives indicators and directives over flow F31. Those connections place KESTREL inside the inspection's population.

The program records this authority in its CO-3.2.1 intake record. If the program believes any request below exceeds this authority, it raises the question with the team lead by 2030-02-25.

## 3. Scope

The inspection covers the KESTREL boundary as the SSP and the system description define it. That includes the IL5 cloud spokes, the on-premises data center, the pipeline, and the fleet ground segment. The IL6 enclave is in scope only for its interconnection records, since nothing flows from it before the ATO.

We inspect against four criteria areas.

1. **Authorization.** The system operates only under a current decision of the government AO, and meets that decision's conditions (DoDI 8510.01, CA-6).
2. **Configuration compliance.** Each asset is hardened to its DISA STIG or SRG and its results are current (the program's CMP, Section 4, and CM-6).
3. **Vulnerability and directive compliance.** Each IAVM notice and tasking order is recorded, assessed, and met by its date, and ACAS results are current (the program's VPMP, Sections 6 and 7, and SI-2 and SI-5).
4. **CSSP alignment and evidence management.** The CSSP agreement is in force and matches the program's plans, and the program can produce its evidence on request (the IRP, Section 8, and the CO-1.3 evidence repository).

The inspection period runs from 2029-01-01 to the start of on-site work.

## 4. Dates

| Event | Date |
|---|---|
| Program confirms its point of contact and receipt of this notice | 2030-02-25 |
| First evidence tranche due | 2030-03-15 |
| Team's questions on the first tranche sent to the program | 2030-03-25 |
| Second evidence tranche due | 2030-04-01 |
| In-brief at the program office | 2030-04-15, 0900 |
| On-site work | 2030-04-15 to 2030-04-19 |
| Out-brief to the program manager and the ISSM | 2030-04-19, 1400 |
| Report to the directing office and the government AO | On or before 2030-05-31 |

## 5. Point of Contact

We expect the program manager to remain accountable for the response, as the SIP's tailoring for CO-3.2 states. We expect the ISSM, Marcus Oyelaran, to be the single point of contact for evidence and scheduling. We also ask that one ISSO be available each day on site to run queries in STIG Manager, ACAS, and Splunk. Please name that ISSO and an alternate in the confirmation due 2030-02-25.

## 6. Evidence Requested in Advance

Furnish each item from the program evidence repository, after the program's own marking and releasability review. Mark each item with its CUI category where one applies. Tell us plainly when an item does not exist, rather than sending a substitute.

### First tranche, due 2030-03-15

| Item | Request |
|---|---|
| E-01 | The current authorization decision and its conditions, with any extension and the AO's decision on it |
| E-02 | The status of every IATT condition, and of every board condition the IATT's condition C4 covers |
| E-03 | The SSP, the system description, and the hardware and software inventory with each asset's STIG or SRG |
| E-04 | The POA&M, with each item's milestones and their history of changes |
| E-05 | The CSSP service agreement annex, its latest annual review, and the CSSP directive record |
| E-06 | The CMP, the VPMP, the IRP, and the Continuous Monitoring Plan, in their current versions |

### Second tranche, due 2030-04-01

| Item | Request |
|---|---|
| E-07 | The current STIG checklist (CKLB) for each asset, exported from STIG Manager, no older than 30 days |
| E-08 | The latest credentialed ACAS scan results for each asset, no older than 30 days |
| E-09 | The IAVM and tasking order register since 2029-01-01, with each directive's applicability and compliance date |
| E-10 | The STIG and patch compliance reports for the last three months |
| E-11 | The evidence completeness reports and quality reviews for every cycle since 2029-07-01 |
| E-12 | The CSSP feed health record for the last 90 days, with every stall and its duration |

## 7. On-Site Conduct

On site, we observe the ISSO running live queries rather than reading prepared screenshots. We also sample assets from the inventory and compare each to its checklist and scan results. We remove nothing from the program, and each artifact we take away goes through the program's releasability review first.

Lt Col Adaeze Brennan (notional)
Inspection team lead, notional cyber readiness inspection team
