# Risk Assessment Report: KESTREL ATO Assessment, RAR-2029-01 Revision 1

> **Notional system.** KESTREL is fictional. This record shows what an independent assessor's reissued Risk Assessment Report holds once the conditions of the first report have been worked.

| Field | Value |
|---|---|
| Report | RAR-2029-01 Revision 1, reissuing RAR-2029-01 of 2030-03-06 (`evidence/RK-1.7.1/delivery-rar.md`) |
| Party | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti (notional), with Imogen Thrale and Anselm Varga (both notional) |
| Answers | Item 2 of the addendum under C11, due 2030-07-24, and the ISSM's C13 request of 2030-07-17 (`evidence/GV-5.7.3/c13-request-rar-reissue.md`) |
| Delivery date | 2030-08-28, on the demo clock, 35 days after the item's date of 2030-07-24 |
| Delivered to | The government AO, Dana Whitfield as program manager, Marcus Oyelaran as ISSM, Jordan Ellery as PMO ISSE, and the risk owners named below |
| Inputs | RAR-2029-01, SAR-2029-01, ASR-2030-01 Revision 1, SCA-2030-06, SCA-2030-07, the PT-2030-01 report of 2030-07-19, the C4 confirmations of 2030-07-29, the addendum of 2030-07-31, the risk register as it stands on 2030-08-28, the POA&M, and the 2030-Q2 threat brief |
| Method | Section 1 of the Risk Management Program Charter, unchanged from RAR-2029-01 |
| Handling | Notional, Unclassified |

## 1. Summary

The aggregate residual risk of operating KESTREL is now **Moderate**, under the scope limits in Section 6. AGG-1 falls from High at 3 x 5 to Moderate at 2 x 5. The fall rests on the hands-on test PT-2030-01 and on the live confirmations of the flight safety and keys tier.

The fall is narrow. PT-2030-01 reached no Tier 0 credential, no production identity, no mission data, and no release signature. It also showed two known weaknesses still exploitable, and no detection fired on either. One of them, the bearer session cookie, replays through the edge from outside the boundary.

The branch also found, in SCA-2030-08, that five syslog listeners were closed at the forwarders' host firewall until 2030-08-12. That gap holds the CyberArk vault records among others. It keeps AGG-1's likelihood at 2 rather than 1.

**Recommendation.** The branch recommends an ATO with the conditions and exclusions in SCA-2030-08, Section 9. The branch does not recommend an ATO whose scope ignores ruling 3 of the AO's decision of 2030-05-31, and Section 6 explains why that ruling needs the AO's decision first.

## 2. Where the First Report's Conditions Stand

| No. | Condition in RAR-2029-01 | Standing on 2030-08-28 | Evidence |
|---|---|---|---|
| R-1 | A full penetration test of production reports, with each Critical or High finding closed or accepted | Met. PT-2030-01 reported on 2030-07-19 and rates no finding Critical or High | `evidence/AP-3.5.1/delivery-pt-2030-01-report.md` |
| R-2 | Backups of the source repository, the registry, and the data lake, restore-tested, with POAM-2028-002 reconciled | Met. Both product backups passed restore tests by 2030-04-09, and the state copy and an Arizona rebuild were shown in July | `infra/backup/poam-2028-002-reconciliation.md`, `evidence/RC-2.3.2/state-copy-and-arizona-rebuild-2030-07.md` |
| R-3 | Live confirmations closed for every component that will carry production traffic, with the rest on POA&M items | Met in the flight safety and keys tier, with four components excluded. The mission data tier's open confirmations rest on POAM-2030-006 to 2030-12-18 | `evidence/GV-5.7.3/c4-flight-safety-confirmations-2030-07.md`, CCB-2027-209 and CCB-2027-212 |
| R-4 | No AI use case in operational use without Certification to Field, and neither agent deployed until the AO decides | Standing. No use case holds a certification, ACC-2029-001 stays refused, and ACC-2029-002 covers development and test only | `tools/pentest/red-team.yaml`, `evidence/GV-5.7.2/decision-ato-pkg-2030-01.md` |
| R-5 | Every SAR finding on a POA&M item or a risk acceptance | Met. `tools/poam/check.py` passes on 2030-08-28 with every past-due SAR finding carried | `tools/poam/poam.yaml` |
| R-6 | The monthly summary carries each finding and milestone into the ATO | Standing. The July summary was filed on its date | `evidence/RK-1.8.2/summary-2030-07.md` |

## 3. How Risk Was Scored

The scales and tiers are those of RAR-2029-01, Section 2. Likelihood and impact each run from 1 to 5, and a product of 4 to 6 is Low, 8 to 12 Moderate, and 15 to 16 High. The branch again scores the worst a component can do, not what it usually does.

## 4. Threat Context

The 2030-Q2 brief of 2030-06-27 added no technique, and no tracked actor changed its targets (`evidence/RK-2.2.3/2030-Q2.md`). TTP-2029-001 still would succeed against an answer. TA-01 still targets design data, mission software, and test results.

PT-2030-01 adds what the brief could not. A copied session cookie for GitLab, Artifactory, Jira, Dependency-Track, Splunk, or Pomerium replays from another host. Through Pomerium it replays from outside the boundary, as the ISSM's re-tier of TPF-2030-001 on 2030-07-22 accepts (`evidence/AP-3.5.1/pt-2030-01-findings.md`).

## 5. The Risks This Revision Restates or Adds

### 5.1 The Combined Risks

| Combined risk | RAR-2029-01 | This revision | Tier | What the tier requires |
|---|---|---|---|---|
| AGG-1, control effectiveness in production is unproven | 3 x 5 = 15, High | 2 x 5 = 10, Moderate | Flight safety and keys | The AO's treatment or acceptance |
| AGG-2, AI use cases are not shown safe to field | 2 x 5 = 10, Moderate | 2 x 5 = 10, Moderate, unchanged | Flight safety and keys | The AO's treatment or acceptance |
| AGG-3, the pipeline cannot be recovered if lost | 3 x 4 = 12, Moderate | 1 x 4 = 4, Low | Mission data | Carried |

**AGG-1.** The four parts of AGG-1 have each moved. A hands-on test of production has reported, the key tier's confirmations closed or were excluded, the SCTM was corrected on 2030-06-27, and both year 1 cycles have determinations. Impact stays 5, since the release signing path and the ground segment are still in scope.

Likelihood falls to 2 and no lower, for four reasons:

1. Both confirmed weaknesses from PT-ASR-2030-01 were exploited again on the live system, and nothing detected either one (PT-2030-01-F03).
2. The external perimeter block ran from inside the performer's trusted egress range, so it did not test an untrusted origin (observation O-01).
3. The 22 key tier confirmations rest on one table, with no record of each window that the branch could read. The branch counts them as present under its Notional rule and samples five in its 2030-Q3 cycles.
4. Five syslog sources, among them the CyberArk vault records, were closed at the forwarders until 2030-08-12, as ASR-2030-04-F02 states.

**AGG-2.** Nothing has changed the AI picture. No model holds a robustness result, no use case holds a certification, and RT-2029-01 has never reported (`tools/pentest/red-team.yaml`). The gates keep every use case shut, so likelihood stays at 2.

**AGG-3.** The GitLab and Artifactory backups are in place and restore-tested, and each root's state now has a copy in US Gov Arizona. A spoke was rebuilt there on 2030-07-23. The register already scores RISK-2030-004 at 1 x 4, and the branch agrees.

### 5.2 The Penetration Test's Findings

| Finding | Register entry | L x I | Rating | Tier | Branch view |
|---|---|---|---|---|---|
| TPF-2030-001, bearer session cookies replay, now exposed through Pomerium | RISK-2030-013, POAM-2030-027 | 3 x 4 = 12 | Moderate | Flight safety and keys, for GitLab and Artifactory | Raise impact from 3 to 4. The merge separation held in TP-07, but a replayed GitLab or Artifactory session sits on the release path. The 3-day tier deadline has long passed |
| TPF-2030-002, the Confluence shared home mounts without authentication | RISK-2028-005, POAM-2029-001 | 2 x 3 = 6 | Low | Mission data | Agree. Job pods cannot mount it, and reaching the endpoint still needs a foothold |
| PT-2030-01-F01, user consent against the tenant baseline | RISK-2030-014, POAM-2030-037 | 3 x 3 = 9 | Moderate | Mission data | Agree. The 14-day deadline of 2030-08-02 passed |
| PT-2030-01-F02, VDI session hosts with no sensor in live use | RISK-2030-015, POAM-2030-041 | 3 x 3 = 9 | Moderate | Mission data | Agree. The image work of 2030-08-14 lowers nothing until the host logs reach Splunk |
| PT-2030-01-F03, coverage statement missing both known techniques | None of its own | 3 x 2 = 6 | Low | Mission data | Agree with the tester. It is a reason AGG-1 stays at likelihood 2 |
| PT-2030-01-F04, runner-ml holds Contributor over a subscription | POAM-2030-032 | 2 x 2 = 4 | Low | Mission data | Agree |
| PT-2030-01-F05 and F06 | None | 1 x 2 = 2 each | Low | Mission data | Agree. Both are record fixes, filed by 2030-08-27 |

### 5.3 The Branch's New Findings in SCA-2030-08

| Finding | L x I | Rating | Tier | Why |
|---|---|---|---|---|
| ASR-2030-04-F01, POAM-2028-005's closure rests on records the repository does not show | 2 x 3 = 6 | Low | Mission data | The eleven Confluence findings may be fixed, but no filed record shows it. Ruling 3 already excludes any still open from production scope |
| ASR-2030-04-F02, five syslog listeners closed at the forwarders until 2030-08-12 | 3 x 4 = 12 | Moderate | Flight safety and keys, for the CyberArk vault records | Privileged session records may not have reached Splunk for as long as the forwarders have run. The detections that read them could not have fired |
| ASR-2030-04-F03, POAM-2028-002 still marks a milestone done that has no record | 1 x 2 = 2 | Low | Analytic availability and development | A register accuracy fault, not a recovery gap |

### 5.4 The Other Open Register Entries

The branch read every other open entry in `tools/risk/register.yaml` against its source on 2030-08-28. It agrees with each current score, with three notes:

1. RISK-2030-011, the register's copy of AGG-1, still reads 3 x 5 High. The owner should re-score it to 2 x 5 on this revision.
2. RISK-2030-001 waits on the AO and SCA reading of PT-2030-01. The branch reads the report as meeting R-1 and scores the risk 1 x 5 = 5, Low, for the paths tested.
3. RISK-2028-003, the ten products with no reviewed threat model, stays 3 x 3 Moderate. POAM-2028-004 has no funded modeling, and Section 6 explains how it bears on scope.

## 6. Aggregate Residual Risk and Scope

Across the restated and new risks, the highest rating is Moderate, so the aggregate is **Moderate**. The Moderate risks in the flight safety and keys tier are AGG-1, AGG-2, RISK-2028-010, RISK-2029-101, RISK-2029-102, TPF-2030-001 for the release path, and ASR-2030-04-F02. The PMO ISSE's ceiling in that tier is Very Low, so each needs the AO's treatment or acceptance.

This rating holds only for a scope that keeps out every AI use case and both agents. It also keeps out the four components CCB-2027-209 named, the model withdrawal job, the spare aircraft, fleet restoration, and the onboard runtime. With any of these in scope, AGG-1 or AGG-2 returns toward High.

Ruling 3 of 2030-05-31 adds a harder limit. It excludes from production scope any POAM-2028-004 product still unmodeled on 2030-07-31. The ten are GitLab, Artifactory, Dependency-Track, Jira, Splunk, CyberArk, Keyfactor, Panorama, Pomerium, and Ansible Automation Platform (`threat-models/register.yaml`).

Those ten run the release path, the monitoring platform, privileged access, certificates, and firewall management. The controls this report rests on run through them. A scope without them is not KESTREL. A scope with them, under ruling 3 as written, is outside what the AO allowed. The AO must decide how ruling 3 applies before any ATO, and the branch does not decide it.

## 7. Conditions This Revision Recommends

| No. | Condition | Owner | Due |
|---|---|---|---|
| R1-1 | The branch samples five of the 22 key tier confirmations on the live system, and AGG-1 returns to High for the AO's reading if any sample fails | Colette Marchetti, lead assessor, with Imogen Thrale | 2030-09-26, in quarterly-keys-2030-Q3 |
| R1-2 | TPF-2030-001 is fixed for GitLab, Artifactory, and Pomerium, and the replay is retried and fails | Owen Pritchard, Platform Team lead | 2030-09-30, under POAM-2030-027 |
| R1-3 | The program states, from Splunk's own index history, which records from the five closed listeners reached Splunk and since when, and re-runs each detection that reads them | Marcus Oyelaran, ISSM, with the Logging Administrators | 2030-09-30, under ASR-2030-04-F02 |
| R1-4 | The coverage statement and the detections cover the session replay and share mount techniques, shown by a replay that raises an alert | The Security Team | 2030-10-31 |
| R1-5 | The AO decides how ruling 3 applies to the ten unmodeled products before the ATO takes effect | The government AO, on the ISSM's request | Before the ATO decision |

R-4 and R-6 of RAR-2029-01 stand as terms of any ATO.

## 8. Review and Reissue

This revision went to no reviewer before delivery, since its date had already passed. Each risk owner may return a correction under RK-1.7.2, and the branch issues it as an addendum with both positions.

The branch reissues this report again when a sample under R1-1 fails, when a reauthorization trigger fires, or when the year-2-2030 cycle reports, whichever comes first.
