# PT-2030-01 Closeout: Untested Interconnection Sides, Return or Destroy Certificate, and Fix Review

> **Notional system.** KESTREL is fictional. This record shows what an outside penetration tester's closeout of a finished engagement holds.

| Field | Value |
|---|---|
| Provider | Tern Point Security Testing (notional), under the SCA's subcontract IAB-ST-2030-04 (notional) |
| Engagement | PT-2030-01, under ROE-2030-01 as amended by Amendment 1 of 2030-06-27 |
| Written by | Halvard Okafor (notional), engagement lead and test lead |
| Date | 2030-08-22 |
| Delivered to | Colette Marchetti, the SCA's lead assessor (notional), for Marcus Oyelaran, ISSM |
| Answers | The ISSM's request of 2030-07-22 under term T6, and the requests of 2030-08-12 and 2030-08-19 under change 4 |
| Basis | The KESTREL repository as its records stood on 2030-08-22, read without retesting |

## Summary

This closeout answers three open items from our report of 2030-07-19. The certificate under change 4 is late, since it was due on 2030-08-18 and we deliver it four days after that date.

- **T6, change 1.** The ISSM's list of ten flows is incomplete. Fourteen networked flows cross the authorization boundary, and we tested the far side of none. F28 is not a network interconnection, and we tested neither side of it.
- **Change 4.** We returned nothing and destroyed every copy of KESTREL CUI we held, finishing on 2030-08-21. The certificate is in Section 3.
- **Fixes.** We agree that F06's July review answers the finding for July. F03 and F05 are corrected in their records, but the detection each finding asked for is not built. All six findings stay open until a retest.

We also raise one matter of scope. PT-2030-02 is registered as an external test of outside paths only, yet four of our findings and TPF-2030-002 need inside paths to retest.

## 1. Interconnections Whose Far Side Was Not Tested

### 1.1 What our report said

Our report said that Davor Kessling attacked only KESTREL's own addresses and the KESTREL side of each interconnection. That sentence stated the limit that change 1 set. It did not claim that every KESTREL side was exercised, and Section 1.3 corrects it where it read that way.

### 1.2 The list

We built this list from `infra/network/access-point.yaml`, whose `boundary_flows` names each flow that crosses the authorization boundary. We matched each flow to the flow table in `docs/01-system-description.md` and to our daily schedule.

| Flow | Far side | Far side tested | KESTREL side in our window |
|---|---|---|---|
| F7 | Analysts' and partner nations' devices and systems, from the internet | No | Tested at the edge under TP-01. The partner API refused every call |
| F11 | The CSSP's systems, receiving telemetry and incident reports | No | Not exercised as an outbound path in its own right |
| F12 | The enterprise cross domain solution and the IL6 classified enclave | No | Not tested. No path in ROE-2030-01 reached the cross domain transfer gateway |
| F13 | The IL6 classified enclave and the enterprise cross domain solution | No | Not tested, for the same reason as F12 |
| F14 | Performer laptops | No | Tested at the edge and through the Pomerium replay under TP-03 |
| F15 | Performer laptops | No | Tested at the edge, where the VDI brokers answered |
| F17 | CSSP analysts' devices | No | Tested at the edge, where the VDI brokers answered |
| F29 | Approved outside services, such as revocation, time, and DNS sources | No | Tested. Outbound reach held to the allow-listed classes |
| F30 | Public package indexes, image sources, vulnerability sources, and exposure monitoring services | No | Tested. Package hosts were reachable only through Artifactory |
| F31 | The CSSP's indicator and directive service | No | Tested under TP-01. The receiving side accepted only its certificate-authenticated sender |
| F37 | Vendor engineers' devices | No | Tested at the edge, and the vendor split held under TP-06 |
| F38 | Program Office staff on the parent organization's managed devices | No | Tested at the edge, at the access proxy |
| F40 | KESTREL users' approved devices | No | Tested at the edge. The service desk administration paths were refused |
| F44 | KESTREL users' approved devices | No | Tested at the edge. The Confluence administration paths were refused |

F28 is government media carried into the data center's media intake station. The access point register lists it as exempt, since no network connection exists. Neither the government source nor the intake station was in any path, so we tested neither side.

### 1.3 How the list differs from the ISSM's

The ISSM's list of 2030-07-19 holds F11, F31, F14, F15, F38, F40, F44, F28, F29, and F30. We confirm nine of those as networked flows whose far side we did not test.

The list leaves out five flows that `infra/network/access-point.yaml` marks as crossing the boundary. These are F7, F12, F13, F17, and F37. We tested the far side of none of them.

For F12 and F13, we did not test the KESTREL side of the cross domain interface either. ROE-2030-01 set no path to the cross domain transfer gateway, so this was a scope choice in the rules and not a test that failed.

Flows between KESTREL's own sites, such as F19, F20, and F33, ride carrier transport and are not another party's system under test. We do not list them.

## 2. Why the Certificate Is Late

Our report committed us to return or destroy the material by 2030-08-18, and to certify which to the lead assessor. We did not finish by that date, and we did not tell the lead assessor in advance.

The delay is Tern Point's own and not the program's. Our records custodian, Wenna Draycott (notional), scheduled the destruction against the wrong engagement close date. We found the error on 2030-08-19, when the lead assessor passed on the ISSM's second request.

The material stayed on our CMMC Level 2 system under IAB-ST-2030-04 until it was destroyed. No copy left that system during the four extra days, and no person outside the engagement team reached it.

## 3. Return or Destroy Certificate Under Change 4

We certify to the SCA's lead assessor that Tern Point Security Testing (notional) destroyed every copy of KESTREL CUI it held from PT-2030-01. We returned nothing, since the program and the SCA already hold the report and the signed rules.

| Material | Copies held | Action | Method | Date |
|---|---|---|---|---|
| Draft and final report, and its structured copy | Engagement share on the CMMC Level 2 system | Destroyed | Cryptographic erase of the engagement volume | 2030-08-21 |
| Working notes, daily check-in notes, and screenshots | Engagement share and four tester laptops | Destroyed | Cryptographic erase, then a purge of each laptop's drive under NIST SP 800-88 | 2030-08-20 and 2030-08-21 |
| Tool output, captured traffic, and the TP-08 captured frames | Engagement share | Destroyed | Cryptographic erase of the engagement volume | 2030-08-21 |
| The seven TP-03 session cookies and the TP-02 consented token data, which included the test user's own mail and files | Engagement share | Destroyed | Cryptographic erase. The grant itself was revoked on 2030-07-11 | 2030-08-21 |
| ROE-2030-01, Amendment 1, and our signed rules | Engagement share and one printed set | Destroyed | Cryptographic erase, and cross-cut shredding of the printed set | 2030-08-21 |
| Removable media used on the TP-08 bench | Two encrypted drives | Destroyed | Physical destruction by a notional media destruction vendor | 2030-08-20 |

We keep only the subcontract's administrative records, which are the invoice and the timesheets. They name the engagement and the dates but hold no KESTREL CUI.

Wenna Draycott (notional), records custodian, witnessed each step. Ansel Morrow (notional), Tern Point's facility security officer, confirmed the erase logs on 2030-08-21.

Tern Point therefore holds nothing from PT-2030-01 that PT-2030-02 could reuse. For the December retest, we ask the program to furnish the report again under that engagement's own rules.

Certified by Halvard Okafor (notional), engagement lead and test lead, 2030-08-22.

## 4. The Findings the Program Reports as Worked

We judged each item from the records alone and did not retest. Every finding remains open until a retest shows the retried path fails, under `tools/pentest/pentest.yaml`. The program's own records say the same.

| Finding | What the program reports | Our view on 2030-08-22 |
|---|---|---|
| F03 | T1539, T1550.004, and T1039 added to `infra/detection/coverage.yaml` on 2030-07-26, under GAP-12 | Partly agree. The statement is now accurate, but each technique is still uncovered. GAP-12's rules are due 2030-10-31, and a replay or a mount would still raise nothing today |
| F05 | The deception register's reason corrected on 2030-07-26 | Partly agree. The new reason in `infra/deception/deception.yaml` matches `infra/identity/sessions.yaml`. No canary cookie is placed, and placing one waits on a GAP-12 detection, which is a sound order |
| F06 | A July review filed in `infra/network/attack-surface-reviews/` | Agree for July. The review of 2030-07-30 compares the discovery services with our perimeter results, and the two agree. One record shows the practice started, not that it holds each month |

On F06, observation O-01 applies. Our perimeter block started from inside the performer's trusted range. The outside-in discovery services do not depend on that range, so the comparison of listeners is still valid.

The program does not report F01, F02, or F04 as fixed, and the records agree. F01 missed its deadline of 2030-08-02 and is POAM-2030-037. F04 joined POAM-2030-032, and F02 is due 2030-09-17.

### Ratings

Our report gave F03 a severity of Moderate, and F05 and F06 a severity of Low. The program's register rates F03 Low and F05 and F06 Very Low, from our own likelihood and impact inputs on its charter scale. The inputs were meant to drive the program's rating, so we raise no objection.

### TPF-2030-001 and O-01

We agree with the ISSM's re-tier of TPF-2030-001 to exposed in `evidence/AP-3.5.1/pt-2030-01-findings.md`. The access proxy listens at the edge for any source, and nothing shows a client address check after sign-in.

We accept the program's answer to O-01. The records we read hold no confirmation from the performer of its egress range. We will name a block for PT-2030-02 outside both ranges in `infra/identity/adaptive-access.yaml`, and the program's check will test it.

## 5. Retest Scope for PT-2030-02

`tools/pentest/pentest.yaml` registers PT-2030-02 as `kind: external`, with areas set to Outside paths only. The findings record says PT-2030-02 carries the retests of all six findings.

| Item | Path needed | Reachable by an outside-only test |
|---|---|---|
| F01 | A consenting user session, as in TP-02 | No |
| F02 | A live VDI session, as in TP-02 | No |
| F03 | The TP-03 replay and the TP-04 mount from inside the boundary | The Pomerium replay only |
| F04 | An ML Team branch job on runner-ml | No |
| F05 | A records check, with a replay to test any canary | The Pomerium replay only |
| F06 | A records check of the monthly reviews | Yes |
| TPF-2030-001 | The cookie replay, inside and from outside | In part |
| TPF-2030-002 | A mount of the Confluence shared home from inside | No |

We ask the program to add these inside paths and test accounts to PT-2030-02's rules when it is scheduled. Otherwise, the program should name another engagement that retests them. This is for the ISSM to decide with the SCA by the date the rules go out.

## 6. What We Could Not Judge

- Whether the live tenant's consent setting, the session hosts, or runner-ml changed since 2030-07-11. The records do not say, and we did not retest.
- Whether the performer confirmed its egress range. No answer appears in the records we read.
- The findings record, dated 2030-07-22, cites an August review dated 2030-08-27. That date falls after this closeout, so we did not rely on it.
- The notional records the repository describes but does not hold, such as eMASS transmittals and the ISSM's letters to the government AO.

## 7. Signature

Halvard Okafor (notional), engagement lead and test lead, Tern Point Security Testing (notional), 2030-08-22.
