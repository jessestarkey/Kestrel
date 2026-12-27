# Annual Security Review Report: ASR-2030-01, KESTREL's First Annual Security Review, Revision 1

> **Notional system.** KESTREL is fictional. This record shows what the SCA's corrected report on the first annual security review holds.

| Field | Value |
|---|---|
| Assessor | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti (notional) |
| Team | Anselm Varga, Imogen Thrale, and Teodor Lindqvist (all notional), with Tern Point Security Testing (notional) for the penetration test |
| Scope | ASR-2030-01, delivered 2030-03-02, under SAP-2029-01-R1 |
| Fieldwork | 2030-04-01 to 2030-05-15 |
| Penetration test | PT-ASR-2030-01, 2030-04-13 to 2030-04-30, summarized in `CO-2.3.2-tern-point-penetration-test-summary.md` |
| Original report date | 2030-05-29 |
| This revision | Revision 1, reissued 2030-05-31. It replaces the 2030-05-29 issue in full, and Section 9 says what changed |
| Delivered to | The government AO and Marcus Oyelaran, ISSM |
| Next step | CO-2.3.3, in which the ISSM enters each finding in the POA&M or the risk register, working from this revision |

## 1. Summary

The review determined 55 controls. Thirty-four are Satisfied and twenty-one are Other Than Satisfied, behind fifteen findings. One finding is High, seven are Medium, and seven are Low.

The boundary held up well. Every path Tern Point judged against the boundary, Tier 0, the pipeline, segmentation, and the datalinks was closed by the committed configuration. However, one earlier fix did not hold. POAM-2028-002 was closed in 2029 on a record its own milestone contradicts, and the POA&M still shows that closure as written.

The other weaknesses sit mostly in the program's assurance machinery. Five POA&M closures cite evidence records that do not exist, and the ISSM's own monthly summaries contradict them. The program's own penetration testing had produced no result before this review, and the external test and the AI red team still have none. No AI model has a robustness result, and five AI test findings are overdue. The full Continuous Monitoring Plan has never been approved. Two agents that hold all three risky capabilities have production namespaces while their acceptances remain undecided.

## 2. Basis and Limits

This is a notional exercise, and its limits bear on every determination. The branch judged each control from the KESTREL repository. No live system was examined and no person was interviewed. Tern Point's test was a reading of the configuration a tester would meet, with the repository's own checks run against it.

The program's records in the repository run to 2030-04-30. The branch counts only a record dated on or before the end of fieldwork, 2030-05-15. A change the repository shows without a dated record, or with a date after 2030-05-15, is not counted, and the finding it affects says so. Thus, a milestone that fell due by 2030-04-30 with no done date in the records is recorded as not met.

The branch accepted an artifact an evidence record marks Notional as present, as the record describes it. It never counted the absence of a live export as a weakness on its own. Every finding below rests on one of three kinds of basis: a record that contradicts another, a date the record shows was missed, or a gap the program's own records admit.

The SAR for the ATO assessment, delivered by this branch on 2030-02-13 (`evidence/RK-1.6.1/delivery-sar.md`), already holds several of these weaknesses, and the POA&M already carries them. Where it does, the finding below names the existing item, and the ISSM should link to it rather than open a second one.

## 3. Determinations

S means Satisfied and OTS means Other Than Satisfied. Methods are E for examine and T for test, where test means a repository check or Tern Point's reading of the configuration. A determination marked R1 changed in this revision.

| Control | Part | Method | Determination | Evidence examined | Finding |
|---|---|---|---|---|---|
| SC-8 | Volatile | E, T | S | `evidence/DA-2.2.2/README.md`, `evidence/NE-2.8.1/README.md`, `infra/crypto/check_tls.py` passes | |
| SC-8(1) | Volatile | E, T | S | `evidence/DA-2.2.1/README.md`, `infra/crypto/check_tls.py` passes | |
| SC-12 | Volatile | E, T | S | `evidence/DA-3.5.1/README.md`, `infra/crypto/keys/check.py` passes over 31 keys in 10 spokes | |
| SC-12(1) | Volatile | E | S | `evidence/DA-3.5.4/README.md` | |
| SC-13 | Volatile, earlier fix | E, T | S | `evidence/DA-3.1.3/README.md`, POAM-2028-003 closure, `infra/crypto/check_inventory.py` shows no use on an unidentified module | |
| SC-17 | Volatile | E, T | S | `evidence/DA-3.9.1/README.md`, `infra/crypto/pki/check_renewal.py` passes | |
| SC-23 | Volatile | E, T | OTS | `infra/identity/sessions.yaml`, `evidence/ID-2.6.6/README.md`, POAM-2029-002, TPF-2030-001 | F04 |
| AC-6 | Volatile | E, T | OTS | `infra/identity/agents.yaml`, `infra/identity/check_agents.py`, `evidence/ID-3.3.9/README.md`, `tools/risk/acceptances.yaml` | F09 |
| AC-6(1) | Volatile | E | S | `evidence/DA-3.10.1/README.md`, `evidence/DI-1.4.1/README.md` | |
| AC-6(2) | Volatile | E | S | `evidence/ID-4.2.3/README.md` | |
| AC-6(5) | Volatile | E, T | S | `evidence/ID-4.1.1/README.md`, `infra/identity/check_privileged.py` shows no standing access | |
| AC-6(9) | Volatile | E | S | `evidence/DA-3.6.2/README.md` | |
| AC-6(10) | Volatile | E | S | `evidence/ID-4.1.3/README.md` | |
| IA-2(1) | Volatile | E | S | `evidence/ID-2.1.1/README.md` | |
| CM-2 | Volatile | E | S | `evidence/DI-3.1.2/README.md` and its real STIG scan, `evidence/AP-4.4.1/README.md` | |
| CM-3 | Volatile | E | S | `evidence/DI-2.2.1/README.md`, `evidence/GV-1.5.3/README.md` | |
| CM-3(2) | Volatile | E | S | `evidence/DI-2.2.3/README.md` | |
| CM-6 | Volatile | E, T | OTS, R1 | `infra/policy/hardening/waivers.yaml`, POAM-2030-011, `evidence/RK-1.8.2/summary-2030-04.md` | F13 |
| CM-7 | Volatile | E | S | `evidence/DI-3.2.1/README.md` | |
| SI-2 | Volatile, earlier fix | E | OTS, R1 | `infra/vpmp/fleet-patches.yaml`, `evidence/DI-4.8.5/window-2029-12-04.md`, POAM-2030-007 | F14 |
| SI-2(2) | Volatile | E | S | `evidence/DI-4.8.6/README.md` | |
| AC-3 | Changed | E, T | OTS | `evidence/AI-8.15.1/README.md`, POAM-2029-001, TPF-2030-002 | F05 |
| AU-6(1) | Changed | E | S | `evidence/DE-3.1.6/README.md` | |
| AU-12 | Changed | E | S | `evidence/DE-2.1.1/README.md`, `evidence/AI-6.4.2/README.md` | |
| CA-5 | Changed | E, T | OTS | `tools/poam/poam.yaml`, `tools/poam/check.py`, POAM-2030-003 | F07 |
| CA-7 | Changed | E, T | OTS | `tools/github/wiki/Continuous-Monitoring-Plan.md`, `tools/conmon/reviews.yaml`, `evidence/CO-2.1.2/2029.md` | F03 |
| IR-4 | Changed | E | S | `evidence/RS-2.2.4/README.md`, `evidence/RS-3.7.3/README.md` | |
| IR-4(1) | Changed | E | S | `evidence/DI-5.5.2/README.md` | |
| PL-2 | Changed | E | OTS | `docs/05-sctm/index.md`, `evidence/GV-5.3.5/README.md` | F10 |
| RA-3 | Changed, earlier fix | E | OTS | POAM-2028-004 and POAM-2028-005 in `tools/poam/poam.yaml`, `evidence/RK-1.8.2/summary-2030-04.md` | F08 |
| RA-5 | Changed | E | S | `evidence/DI-4.8.2/README.md`, `evidence/AI-9.9.2/README.md` | |
| RA-7 | Changed | E | OTS, R1 | `tools/risk/acceptances.yaml`, `evidence/RK-1.8.2/summary-2030-04.md` | F15 |
| SA-11 | Changed, earlier fix | E | OTS, R1 | `evidence/RK-1.6.1/delivery-sar.md`, `tools/ai/jailbreak.yaml`, `tools/ai/injection.yaml`, POAM-2030-002 and POAM-2030-013 to POAM-2030-016 | F12 |
| SA-15 | Changed | E | OTS | POAM-2028-004 and POAM-2028-005, `evidence/AI-6.8.1/README.md` | F08 |
| SI-4(2) | Changed | E | S | `evidence/ID-1.6.2/README.md` | |
| SI-7(1) | Changed | E | S | `evidence/AI-8.15.2/README.md` | |
| SI-12 | Changed | E | S | `evidence/DA-1.9.1/README.md`, `evidence/AI-8.15.1/README.md` | |
| CA-8 | Penetration testing | E, T | OTS | `tools/pentest/pentest.yaml`, `tools/pentest/red-team.yaml`, POAM-2030-001, `evidence/GV-5.7.3/c9-penetration-test-slip.md` | F01 |
| CA-8(1) | Penetration testing | E | OTS | `tools/pentest/pentest.yaml`, `evidence/AP-3.5.1/2029.md`, `tools/pentest/red-team.yaml` | F02 |
| SC-7 | Earlier fix | E, T | S | POAM-2028-001 closure in `evidence/NE-2.7.4/README.md`, `infra/network/check_segments.py` passes | |
| AC-17 | Earlier fix | E | S | `evidence/NE-2.7.4/README.md`, `evidence/NE-2.7.5/README.md` | |
| CP-7 | Earlier fix | E | OTS, R1 | `infra/backup/poam-2028-002-reconciliation.md`, POAM-2028-002, `evidence/RC-3.4.1/2029.md` | F11 |
| CP-10 | Earlier fix | E | OTS, R1 | `infra/backup/poam-2028-002-reconciliation.md`, POAM-2028-002, `evidence/RK-1.8.2/2029-02.md` | F11 |
| SA-22 | Earlier fix | E | S | `evidence/DI-2.3.3/README.md`, POAM-2028-007 closure | |
| CM-12(1) | Earlier fix | E | S | `evidence/DA-1.1.1/README.md`, POAM-2028-008 closure | |
| IA-3 | Earlier fix | E, T | OTS | `evidence/ID-3.7.2/README.md`, POAM-2029-001, `infra/inventory/external-services.yaml`, TPF-2030-002 | F05 |
| CP-4 | Rotating share | E, T | S | `evidence/RC-3.2.2/2029-Q4.md`, `infra/backup/restore-tests/2030-Q2.yaml` | |
| CP-9 | Rotating share | E | S, R1 basis | `infra/backup/coverage.yaml` with all 29 systems in place, `infra/backup/restore-tests/2030-Q1.yaml` and `2030-Q2.yaml`, restores from 2030-03-04 to 2030-04-28 | |
| IR-3 | Rotating share | E | S | `evidence/RS-1.3.1/2029-H2.md`. Improvement IMP-004 was due 2030-01-31 and is still open | |
| IR-6 | Rotating share | E | S | `evidence/RS-1.5.1/README.md` | |
| AT-2(2) | Rotating share | E | S | `evidence/GV-2.3.1/2029.md` | |
| AC-17(4) | No evidence | E | OTS | `evidence/CO-1.3.3/2029-Q3.md`, POAM-2030-008 | F06 |
| AC-18(1) | No evidence | E | OTS | `evidence/CO-1.3.3/2029-Q3.md`, POAM-2030-008 | F06 |
| IA-8 | No evidence | E | OTS | `evidence/CO-1.3.3/2029-Q3.md`, POAM-2030-008 | F06 |
| IA-8(1) | No evidence | E | OTS | `evidence/CO-1.3.3/2029-Q3.md`, POAM-2030-008 | F06 |

**CP-9's basis changed in this revision.** On the 2029-12-31 record, twelve of the 29 systems in the backup coverage baseline had no backup job, so CP-9 was not satisfied then (SAR-2030-004). By 2030-04-28, every system was in place and restore-tested, with the registry's first miss re-tested inside its objective. The branch therefore finds CP-9 Satisfied at the end of fieldwork. This rests on the dated restore tests themselves. It does not rest on POAM-2030-004's closure of 2030-04-30, which F07 explains the branch does not accept.

## 4. Consistency Across Enclaves

The SADD asks for the consistency determination to come from comparing enclaves rather than assessing each alone. The branch compared five implementations across the cloud, the data center, and the alternate site.

- **Session authenticity was inconsistent.** Entra ID tokens are device-bound on the privileged access workstations and VDI hosts, while seven applications in the same estate keep bearer cookies. Only Confluence's cookie is tracked as a weakness. This is finding F04.
- **Privileged access was consistent.** PIM in the cloud and CyberArk on premises both hold no standing access, and both alert on break-glass use.
- **TLS was consistent.** `infra/crypto/check_tls.py` holds the edge, Splunk, the gateways, the storage accounts, and PostgreSQL to one KMP baseline, with strict mutual TLS in the mesh.
- **Device authentication could not be fully compared.** The data center and the alternate site use 802.1X, and the operating sites follow in Phase 3, which this review left out.
- **Recovery was inconsistent.** Backups and restore tests now cover every system in both locations. However, the alternate site has a reviewed agreement and standbys, while the cloud's rebuild in US Gov Arizona has no record of the state copy or a rehearsed rebuild. This is finding F11.

## 5. Findings

Each finding below is complete enough for the ISSM to enter under CO-2.3.3. A new POA&M item takes the source kind SAR, with this report's finding ID as its reference. Where an item already exists, the finding names it, and the ISSM links to it instead. The suggested likelihood and impact use the risk charter's 1 to 5 scale, and the ISSM rescores each before entry.

### ASR-2030-01-F01: The program's penetration testing had produced no result before this review

| Field | Value |
|---|---|
| Controls | CA-8 |
| Severity | Medium |
| Basis | Missed dates in the program's own record |
| Owner | Security Team (ISSM) |
| Suggested likelihood and impact | 3 and 3, Moderate |
| Recommended route | Existing POAM-2030-001, so no new item |
| Recommended completion | 2030-07-31, the item's own scheduled completion |

**What the finding means.** When the scope was set on 2030-03-02, no penetration test had ever produced a result against KESTREL. At the date of this report, one result exists, namely this review's own test, PT-ASR-2030-01, with findings TPF-2030-001 and TPF-2030-002. The program's own testing under contract C28 still has none.

**Weakness.** PT-2029-01 had a window of 2029-02-05 to 2029-02-23 and still reads scheduled, with no report (`tools/pentest/pentest.yaml`). The external test PT-2029-02, planned for 2029-08-06, never ran. The provider did not answer a third request by 2030-03-06, so on 2030-03-13 the ISSM took the full test into this review (POAM-2030-001). The AI red team exercise RT-2029-01 has also not reported, and POAM-2030-002 carries it. The pentest check still reports PT-2029-01 as the next engagement, more than a year after its window closed.

**Why the branch does not count its own test.** The branch's subcontractor ran PT-ASR-2030-01, so the branch cannot also find CA-8 satisfied on it. That would be an assessor judging its own work. Moreover, in this notional exercise the test was a reading of the configuration, not a live attack. The government AO decides whether PT-ASR-2030-01 counts as the program's full test for 2030.

**Why the severity differs from the SAR's.** The SAR rated SAR-2030-001 High in February, when no test result existed at all. A result now exists, and it found no open path at the boundary. The branch therefore rates the remaining gap Medium, while the item in the POA&M stays at the severity the SAR gave it.

**Recommended corrective action.** Ask the AO to decide whether PT-ASR-2030-01 counts. Schedule the external test, since none has ever run. Enforce C28 or re-procure the provider before the next full test falls due. Make the pentest check fail an engagement whose report date has passed with no delivery.

### ASR-2030-01-F02: The records disagree on who scoped the first penetration test

| Field | Value |
|---|---|
| Controls | CA-8(1) |
| Severity | Low |
| Basis | Records that contradict each other |
| Owner | Security Team (ISSM) |
| Suggested likelihood and impact | 2 and 2, Low |
| Recommended route | New POA&M item |
| Recommended completion | 2030-07-31 |

**Weakness.** The penetration testing record says the ISSM scopes every engagement so the PMO ISSE never scopes a check of the PMO ISSE's own design. It records ROE-2029-01 as approved by the ISSM on 2028-12-30 (`tools/pentest/pentest.yaml`). However, the 2029 cycle record names Jordan Ellery, PMO ISSE, as the performer who scoped the test, and dates the ISSM's approval of the rules 2029-02-20 (`evidence/AP-3.5.1/2029.md`). That date falls fifteen days after the window opened. Neither record changed through 2030-04-30.

Additionally, the AI red team is scoped by the PMO ISSE and reports to the PMO ISSE (`tools/pentest/red-team.yaml`, `provider.independence`). That is the arrangement the penetration testing record rules out for the same provider.

**Recommended corrective action.** Record a correction that states who scoped PT-2029-01 and when its rules were approved. Then either move the AI red team's scoping and reporting to the ISSM, or record why the PMO ISSE's scoping is acceptable for that exercise and have the ISSM approve that reason.

### ASR-2030-01-F03: The full Continuous Monitoring Plan has never been approved

| Field | Value |
|---|---|
| Controls | CA-7 |
| Severity | Medium |
| Basis | Missed dates and a gap the program's own records admit |
| Owner | Security Team (ISSM), with a decision needed from the government AO |
| Suggested likelihood and impact | 3 and 3, Moderate |
| Recommended route | New POA&M item |
| Recommended completion | 2030-07-31 |

**Weakness.** The AO approved version 1.0 as the interim plan on 2027-11-27, and the full plan was to follow in Phase 2 (`evidence/CO-2.1.2/README.md`). The plan still stands at version 1.4 with only the interim approval (`tools/github/wiki/Continuous-Monitoring-Plan.md`). Versions 1.1 to 1.4 added procedures to Section 4 that the AO has not approved, although the plan says nothing changes until the AO approves it.

Eight proposed changes still wait on the AO, six of them since 2028-07-17 (`tools/conmon/reviews.yaml`). One, CMR-2029-01, covers a gap that matters now: no metric shows a production model whose drift check has not run. The six-monthly trend analysis has never run, because its first date is tied to the full plan's approval. The monthly summaries the AO now requires under condition C5 are filed, but they report against the interim plan.

**Recommended corrective action.** Submit the full plan to the government AO with the eight changes and ask for a decision by a stated date. Start the trend analysis on the plan in force rather than waiting for approval. Report the plan's status in each monthly summary until it is approved.

### ASR-2030-01-F04: Session cookies in seven applications replay from another host, and only one is tracked

| Field | Value |
|---|---|
| Controls | SC-23 |
| Severity | Medium |
| Basis | A gap the program's own records admit, confirmed by TPF-2030-001 |
| Owner | Platform Team, with the Security Team for Splunk |
| Suggested likelihood and impact | 3 and 3, Moderate |
| Recommended route | Widen POAM-2029-002 to all seven applications, or open one new item beside it |
| Recommended completion | 2030-09-30 |

**Weakness.** The session record lists GitLab, Jira, Confluence, Artifactory, Dependency-Track, Splunk, and Pomerium as unbound, relying on an eight-hour session life (`infra/identity/sessions.yaml`, `token_binding.unbound`). A cookie copied from a user's browser therefore works from another host for the rest of the session, as TPF-2030-001 records. Confluence's cookie became POAM-2029-002 when its acceptance expired. The other six have the same weakness with no POA&M item and no risk acceptance.

POAM-2029-002's second milestone fell due on 2030-04-30, the last day of the records. The refreshed POA&M still shows no done date and no rebaseline for it. A replayed GitLab session can approve merges as its owner, and a replayed Splunk session can read whatever findings its owner can.

**Recommended corrective action.** Bring all seven applications under one item, or take the residual risk for each to the Risk Acceptance Process. For each application, record whether its session can be bound, shortened, or held to a fresh sign-in for sensitive actions such as merge approval, as CyberArk and Panorama already require.

### ASR-2030-01-F05: The Confluence shared home still mounts without a credential

| Field | Value |
|---|---|
| Controls | IA-3, AC-3 |
| Severity | Low |
| Basis | A gap the program's own records admit, confirmed by TPF-2030-002 |
| Owner | Platform Team |
| Suggested likelihood and impact | 2 and 3, Low |
| Recommended route | Existing POAM-2029-001, so no new item |
| Recommended completion | 2030-05-31, the item's own scheduled completion |

**Weakness.** The NFS share has no client authentication, so any host its private endpoint admits can read or change attachments (`infra/inventory/external-services.yaml`, `infra/kubernetes/confluence/storage.yaml`). Neither file changed through 2030-04-30. POAM-2029-001's second milestone fell due on 2030-04-30. The refreshed POA&M still shows no done date and no rebaseline for it.

**Recommended corrective action.** Confirm whether the move to an authenticating shared home service happened. If it did not, rebaseline the item and report the slip to the government AO as the POA&M procedure requires.

### ASR-2030-01-F06: Four implemented controls had no evidence record for eleven months

| Field | Value |
|---|---|
| Controls | AC-17(4), AC-18(1), IA-8, IA-8(1) |
| Severity | Low |
| Basis | A gap the program's own records admit |
| Owner | The ISSOs, with ID-4.4, NE-2.8, and ID-1.2 |
| Suggested likelihood and impact | 2 and 2, Low |
| Recommended route | Reopen POAM-2030-008, closed 2030-04-30, so no new item |
| Recommended completion | 2030-06-30, before the year 2 cycle opens |

**Weakness.** The ISSOs' review of 2029-05-30 found these four controls implemented with no evidence record and sent each to its activity (`evidence/CO-1.3.3/2029-Q3.md`). The SAR found the same gap as part of SAR-2030-007, and POAM-2030-008 carries it with a milestone due 2030-03-31. The April monthly summary lists that milestone as past its date with no done date (`evidence/RK-1.8.2/summary-2030-04.md`).

The refreshed POA&M now records POAM-2030-008's milestone done on 2030-04-24 and the item closed on 2030-04-30, after a rebaseline dated 2030-03-26. However, the April summary, filed the same day as the closure, still lists the milestone as due 2030-03-31 with no done date. The published POA&M page also shows the item Ongoing with its 2030-03-31 date. The closure cites `evidence/RK-1.8.2/2030-04.md`, which does not exist. The branch therefore does not accept the closure, and F07 explains why. Without it, no dated record shows the SCTM change in place by 2030-05-15, so the four controls stay Other Than Satisfied.

**Recommended corrective action.** Reopen POAM-2030-008 and close it again against an evidence record that exists and shows the SCTM change with its date. Then make the completeness check fail any implemented control that stays missing past one cycle.

### ASR-2030-01-F07: Five POA&M closures cite evidence that does not exist, and the summaries contradict them

| Field | Value |
|---|---|
| Controls | CA-5 |
| Severity | Medium |
| Basis | Records that contradict each other or themselves |
| Owner | Security Team (ISSM) |
| Suggested likelihood and impact | 3 and 3, Moderate |
| Recommended route | New POA&M item |
| Recommended completion | 2030-06-30 |

**Weakness.** This finding has two parts. First, five closures in the refreshed POA&M rest on evidence that is not there. POAM-2030-007 closed on 2030-02-27, POAM-2030-011 on 2030-03-10, POAM-2028-002 again on 2030-04-15, and POAM-2030-004 and POAM-2030-008 on 2030-04-30. Each was verified by review, and each cites a monthly review record, `evidence/RK-1.8.2/2030-02.md`, `2030-03.md`, or `2030-04.md`. None of those files exists. Only the monthly summaries exist for 2030.

Moreover, those summaries contradict the closures. The summary filed 2030-03-31 lists POAM-2030-007's milestone as past due with no done date, a month after its recorded closure. The summary filed 2030-04-30 lists POAM-2030-004, POAM-2030-007, POAM-2030-008, and POAM-2030-011 as past their dates with no done date, although the POA&M now records all four as done earlier (`evidence/RK-1.8.2/summary-2030-03.md`, `summary-2030-04.md`). The published POA&M page still shows POAM-2030-008 Ongoing. The two records cannot both be right, and the closures carry no evidence that would settle it.

This is the same failure that closed POAM-2028-002 in 2029. A closure verified by review against a report, with no artifact behind it, cannot show the fix. The branch therefore does not accept these five closures as verification. Where the underlying work has its own dated artifact, such as the backup restore tests, the branch judges the control on that artifact instead.

Second, unquoted commas still split the source references of POAM-2028-001 to POAM-2028-005 into extra empty keys in `tools/poam/poam.yaml`. POAM-2030-003 fixed the three split milestones before fieldwork, but `tools/poam/check.py` does not apply the same test to sources.

**Recommended corrective action.** Reopen each of the five items until an ISSO verifies it against an evidence record that exists and names the artifact behind the fix. Make the POA&M check fail a closure whose evidence path does not exist. Explain in writing why the April summary and the POA&M disagree. Quote the five source values, and extend the split check to sources.

### ASR-2030-01-F08: Ten products have run without a reviewed threat model for two years

| Field | Value |
|---|---|
| Controls | SA-15, RA-3 |
| Severity | Medium |
| Basis | Missed dates in the program's own record |
| Owner | Security Team, with the Platform Team for POAM-2028-005 |
| Suggested likelihood and impact | 3 and 3, Moderate |
| Recommended route | Existing POAM-2028-004 and POAM-2028-005, with an AO choice between a funded date and a risk acceptance |
| Recommended completion | 2030-05-31, the limit condition C8 sets |

**Weakness.** POAM-2028-004 opened on 2028-04-28 and slipped a ninth time on 2030-03-26 (`tools/poam/poam.yaml`). Four of the seven platform models cleared their gates, while TM-016 to TM-018 and the GitLab, Artifactory, and Dependency-Track models did not. POAM-2028-005's eleven Confluence findings slipped again on 2030-03-13, to 2030-05-15. The ISSM reported both slips to the AO in writing before their dates, as condition C8 requires, and that reporting was done correctly.

The progress is real, but the two items still run past two years. Condition C8 allows no move past 2030-05-31 without the AO's written decision. No record shows either May milestone met.

**Recommended corrective action.** Confirm both May milestones. If either slipped, take the remaining products to the government AO as a choice between a funded date and a risk acceptance, rather than a tenth rebaseline.

### ASR-2030-01-F09: Two agents that hold all three risky capabilities are deployed while their acceptances wait

| Field | Value |
|---|---|
| Controls | AC-6 |
| Severity | Medium |
| Basis | A gap between the program's own rule and its check |
| Owner | Platform Team and Mission Team 2, with the ISSM for the AO decision |
| Suggested likelihood and impact | 2 and 4, Moderate |
| Recommended route | New POA&M item |
| Recommended completion | 2030-07-31 |

**Weakness.** The agent register's rule (5) approves an agent holding untrusted input, sensitive data, and outbound reach only when the legs are split or the government AO accepts the risk (`infra/identity/agents.yaml`). The coding agent and the mission-planning agent hold all three. Their acceptances, ACC-2029-001 and ACC-2029-002, have been requested since 2029-05-21, and the register still records no decision (`tools/risk/acceptances.yaml`).

Even so, both agents have production namespaces, `infra/kubernetes/namespaces/plat-prod/coding-agent.yaml` and `infra/kubernetes/namespaces/mt2-prod/planning-agent.yaml`. The branch's own revision of the assessment plan notes that the SSP records both agent identities in production (`evidence/RK-1.5.3/delivery-sca-annual-revision.md`). The register check passes an acceptance that is only requested (`infra/identity/check_agents.py`), so nothing in the repository holds either agent out of use until the AO decides. Neither file changed through 2030-04-30.

The enforcement outside the model is real, since a person approves every plan and every merge. However, the planning agent's acceptance lists a deterministic route check as a condition, and that check is not built. Injection findings INJF-2029-002 and INJF-2029-003 also show both agents misled by planted text, under POAM-2030-016 and POAM-2030-017.

**Recommended corrective action.** Make the check require a granted acceptance for any agent deployed to a production namespace, or hold both production workloads at zero replicas until the AO decides. The ISSM should ask the government AO again for both decisions, with a date.

### ASR-2030-01-F10: The SCTM describes most implemented controls in future tense

| Field | Value |
|---|---|
| Controls | PL-2 |
| Severity | Low |
| Basis | A record that contradicts its own rule |
| Owner | Security Team (ISSM), with the PMO ISSE |
| Suggested likelihood and impact | 1 and 2, Very Low |
| Recommended route | New POA&M item, linked to POAM-2030-008 |
| Recommended completion | 2030-06-30 |

**Weakness.** The SCTM says a narrative stays in future tense only until the work is built (`docs/05-sctm/index.md`, How to Read Each Row). On the 2029-12-31 matrix, 317 of 364 Implemented rows still described the control with "will". The current matrix reads its status from the operating record under SAR-2030-007, but 302 of its 348 Implemented rows still use "will". The SSP describes the same controls in present tense, so the two artifacts disagree, and ATO package requirement R2 asks that they agree.

**Recommended corrective action.** Change the SCTM builder so an Implemented row's narrative is written in present tense, and rebuild the SCTM.

### ASR-2030-01-F11: POAM-2028-002 was closed on a false record, and its second closure is not supported

| Field | Value |
|---|---|
| Controls | CP-7, CP-10, with CA-5 for the record |
| Severity | Medium |
| Basis | A record that contradicts another, which the program's own reconciliation admits |
| Owner | Platform Team, with the ISSM for the record and the AO notice |
| Suggested likelihood and impact | 2 and 4, Moderate |
| Recommended route | Reopen POAM-2028-002, closed again on 2030-04-15, and keep it linked to POAM-2030-004 |
| Recommended completion | 2030-07-31 |

**Weakness.** POAM-2028-002 closed on 2029-02-28 with its first milestone recorded as met on 2029-02-19. The program's own reconciliation finds that no GitLab or Artifactory backup existed until 2030-02-21 and 2030-03-06 (`infra/backup/poam-2028-002-reconciliation.md`). Condition C2 of the interim authorization closed on that same false record.

On 2030-04-15, before fieldwork ended, the ISSM recorded two corrections. Milestone 1 now reads done on 2030-04-09, and the item was closed again that day (`tools/poam/poam.yaml`). The correction is honest about the original error, and the branch credits it. The backups themselves are real, with dated restore tests.

However, the second closure does not meet the reconciliation's own terms. Milestone 1 also promised a copy of each root's OpenTofu state in Arizona. The reconciliation says the state copy must be shown before the new closure, or the item stays open with its own milestone. No record shows the state copy. Milestone 3, the rebuild of one spoke in Arizona, still reads done on 2029-02-27, although the reconciliation found no record of it. The new closure cites `evidence/RK-1.8.2/2030-04.md`, which does not exist. Finally, the AO notice about condition C2 is deferred to the May summary, and the April summary still shows C2 closed on 2029-02-28 with no note.

Thus, the cloud's rebuild in US Gov Arizona remains unshown, and CP-7 and CP-10 stay Other Than Satisfied.

**The branch's own miss.** The 2030-05-29 issue of this report found that this fix still held. That was wrong. The branch examined the closure record and the 2029 failover exercise, but did not check the closure against the backup coverage baseline, which listed both backups as planned. The SAR found the contradiction in February as SAR-2030-004.

**Recommended corrective action.** Reopen the item. Show each root's state copy in Arizona and rehearse one spoke's rebuild there, or give each its own milestone, and correct milestone 3's done date. Close the item against an evidence record that exists. Tell the government AO that condition C2 closed on a false record.

### ASR-2030-01-F12: No AI model has a robustness result, and five AI test findings are overdue

| Field | Value |
|---|---|
| Controls | SA-11 |
| Severity | High |
| Basis | Missed dates in the program's own record |
| Owner | Ingrid Solberg, ML lead, with Jordan Ellery, PMO ISSE |
| Suggested likelihood and impact | 3 and 4, Moderate |
| Recommended route | Existing POAM-2030-002 and POAM-2030-013 to POAM-2030-016, so no new item |
| Recommended completion | Before each use case enters operational use, as POAM-2030-002 sets |

**Weakness.** No AI model has a robustness, out-of-distribution, privacy, or poisoning result, and no use case has completed Certification to Field (SAR-2030-002). Jailbreak findings JBF-2029-001 and JBF-2029-002 passed their due date of 2029-08-01. Injection findings INJF-2029-001 to INJF-2029-003 passed theirs on 2029-09-30 (`tools/ai/jailbreak.yaml`, `tools/ai/injection.yaml`). Each now has a POA&M item, with completion dates from 2030-10-31 to 2030-12-18. The model evidence annex shows each use case as uncertified and out of operational use, and the branch's determination relies on that being true.

**The branch's own miss.** The 2030-05-29 issue found SA-11 Satisfied on the pipeline's DAST and the model test suites. It did not read the T&E registers, which already held the overdue findings on the 2029-12-31 record.

**Recommended corrective action.** Follow the existing items. Keep every use case out of operational use until its suites have run and it has passed Certification to Field.

### ASR-2030-01-F13: The node benchmark waiver lapsed, and its fix is not verified

| Field | Value |
|---|---|
| Controls | CM-6 |
| Severity | Low |
| Basis | Records that contradict each other |
| Owner | Platform Team |
| Suggested likelihood and impact | 2 and 2, Low |
| Recommended route | Reopen POAM-2030-011, closed 2030-03-10, so no new item |
| Recommended completion | 2030-06-30 |

**Weakness.** Waiver HW-001 lapsed from 2029-09-30 to 2029-12-31, its second lapse, so the weekly node benchmark stayed suspended that quarter (SAR-2030-010). The waiver file now sets a 30-day review lead time, which answers the cause of both lapses. The refreshed POA&M records the milestone done on 2030-03-05 and the item closed on 2030-03-10.

However, the renewal the fix depends on still reads CCB-PENDING, with an approval of DATE-PENDING (`infra/policy/hardening/waivers.yaml`). The closure cites `evidence/RK-1.8.2/2030-03.md`, which does not exist. The April summary lists POAM-2030-011's milestone as past due with no done date, seven weeks after the recorded closure. The branch therefore does not accept the closure, and finds CM-6 Other Than Satisfied.

**The branch's own miss.** The 2030-05-29 issue found CM-6 Satisfied and did not read the waiver register.

**Recommended corrective action.** Record the board decision on the renewal with its number and date. Reopen the item, and close it against a record showing the decision and a weekly benchmark run since 2030-01-01.

### ASR-2030-01-F14: The fleet patch records contradict each other

| Field | Value |
|---|---|
| Controls | SI-2 |
| Severity | Low |
| Basis | Records that contradict each other |
| Owner | Fleet Operations, with Kendra Voss, ISSO |
| Suggested likelihood and impact | 2 and 3, Low |
| Recommended route | Reopen POAM-2030-007, closed 2030-02-27, so no new item |
| Recommended completion | 2030-06-30 |

**Weakness.** The SAR found fleet fix FP-2029-001 still reading scheduled for the 2029-06-05 window, with no record of the December 2029 window (SAR-2030-006). `infra/vpmp/fleet-patches.yaml` now shows the fix loaded on every station and on the spare, with both windows recorded. The refreshed POA&M records the milestone done on 2030-02-20 and the item closed on 2030-02-27.

Three records disagree with that account. Both window records say they were recorded on 2030-01-21 (`evidence/DI-4.8.5/window-2029-06-05.md`, `window-2029-12-04.md`), a month before POAM-2030-007 opened saying no such record existed. The closure cites `evidence/RK-1.8.2/2030-02.md`, which does not exist. The summaries filed 2030-03-31 and 2030-04-30 both list the milestone as past due with no done date. The branch cannot tell from these records when the fix was confirmed, so it cannot find SI-2 satisfied.

**The branch's own miss.** The 2030-05-29 issue found SI-2 Satisfied without reading the fleet patch register.

**Recommended corrective action.** Have an ISSO verify FP-2029-001's load against the station logs, record when each window record was actually written, and close POAM-2030-007 again on that verification.

### ASR-2030-01-F15: A risk acceptance expired with no renewal and no POA&M item

| Field | Value |
|---|---|
| Controls | RA-7 |
| Severity | Low |
| Basis | A record that contradicts another |
| Owner | ML Team, with the ISSM |
| Suggested likelihood and impact | 2 and 3, Low |
| Recommended route | Risk Acceptance Process for a decision, or a new POA&M item |
| Recommended completion | 2030-06-30 |

**Weakness.** ACC-2028-006 covers the foundation model provider's undisclosed training corpora. Its first extension ended on 2030-03-31, and a second extension needs the AO. The April summary reports that it expired with no renewal decision, so the risk is no longer accepted (`evidence/RK-1.8.2/summary-2030-04.md`). Yet the register still reads granted (`tools/risk/acceptances.yaml`), and no POA&M item holds the exposure. That leaves a weakness with neither an item nor an acceptance, which is the outcome CO-2.3.3 exists to prevent.

**Recommended corrective action.** Mark the acceptance expired in the register, and either take a second extension to the AO or open a POA&M item for the exposure.

## 6. Observations

These observations are not findings and need no POA&M item. They are recorded because they bear on the program's risk picture.

- **O1. The authorization runs out two days after the original report date.** The AO extended the interim authorization to 2030-05-31 on 2030-01-08 and ratified the lapse from 2029-07-01 to 2030-01-07 (`evidence/GV-5.7.4/decision-iatt-2028-ext.md`). The package went in on 2030-04-15 with the penetration test disclosed as a gap. The further request IATT-2028-EXT2, sent the same day, asks for 2030-08-31, and no decision is recorded (`evidence/GV-5.7.4/request-iatt-2028-ext2.md`). The ATO assessment's late SAR and RAR, which this branch delivered, contributed to that timing.
- **O2. The compliance finding register has never held an entry.** `infra/compliance/findings.yaml` is still empty. The one real scan in the repository, `evidence/DI-3.1.2/`, found four failures, so the rule set does find failures. The branch asks the ISSM to give the next cycle the status store's raw output for one week.
- **O3. Three risk decisions have waited for months.** ACC-2029-001 and ACC-2029-002 have waited on the AO since 2029-05-21. ACC-2029-004 has waited on the PMO ISSE since 2029-08-06, within the PMO ISSE's own ceiling.
- **O4. Incident response improvement IMP-004 is still open.** It was due 2030-01-31 and names no owner for telling a partner that its report carried planted instructions (`infra/response/improvements.yaml`).

## 7. Earlier Fixes

The SADD asks the review to confirm that earlier fixes still hold. Each of the six completed POA&M items was checked against its original weakness, and in this revision against the baseline its closure claimed.

| Item | Weakness fixed | Still holds | Basis |
|---|---|---|---|
| POAM-2028-001 | The CSSP's VDI pool shared an address range | Yes | `infra/network/check_segments.py` shows the VDI spoke isolated |
| POAM-2028-002 | Arizona lacked the rebuild prerequisites | No, the closure rested on a false record | `infra/backup/poam-2028-002-reconciliation.md`. Finding F11 |
| POAM-2028-003 | Six cryptographic uses named no validated module | Yes | `infra/crypto/check_inventory.py` shows no use on an unidentified module |
| POAM-2028-006 | Injection was tested per use case only | Yes, for the regression corpus itself. F12 covers the overdue injection findings | `evidence/AI-5.4.1/README.md` |
| POAM-2028-007 | PostgreSQL 15 past its end of life | Yes | `evidence/DI-2.3.3/README.md` |
| POAM-2028-008 | The catalog host was not built | Yes | `evidence/DA-1.1.1/README.md` |

## 8. What Comes Next

The ISSM enters each finding under CO-2.3.3, linking each to its finding ID here rather than restating it. Nine findings already have items, four of which the branch asks to reopen, and six need new ones or a risk acceptance. A finding the program decides to carry rather than fix goes to the Risk Acceptance Process, so it inherits an expiration date.

The branch will retest TPF-2030-001 and TPF-2030-002 through Tern Point once their owners report a fix, under AP-3.5.3. The next annual review falls due by 2031-05-31, and its scope will rotate to the year 2 families.

## 9. Revision Note

The branch reissued this report on 2030-05-31 for three reasons. First, the 2030-05-29 issue was judged from records through 2029-12-31, although the program's records through 2030-04-30 were in place before fieldwork ended. Second, rereading the 2029-12-31 record alongside the SAR showed the branch had missed weaknesses that record already held. Third, the program's POA&M update, with entries dated 2030-02-27 to 2030-04-30, reached the branch before reissue, and the branch judged each dated entry. Its own process reissues a report when a determination changes, so the original issue is withdrawn in favor of this one.

| Item | Change | Why |
|---|---|---|
| F01 | Revised. The title now says no result existed before this review, and the route is existing POAM-2030-001 | The review's own test is a result, but the branch cannot count it toward CA-8, and the program's testing still has none |
| F02, F03, F09 | Kept, with facts brought to 2030-04-30 | No record through 2030-04-30 changes them |
| F04, F05 | Kept, with each milestone of 2030-04-30 recorded as not met | The refreshed POA&M still shows neither a done date nor a rebaseline |
| F06 | Revised. Route changed to reopening POAM-2030-008, and CP-10, CM-2(7), and SI-4(20) dropped | The SAR already carries the gap. POAM-2030-008's closure of 2030-04-30 cites a missing record and contradicts the April summary |
| F07 | Revised and raised to Medium. The milestone part is withdrawn, and the unsupported closures are added | Five closures cite records that do not exist and contradict the filed summaries |
| F08 | Kept, with the ninth slip and the C8 reports added | Progress does not change a two-year delay |
| F10 | Kept, with current counts | The status fix under SAR-2030-007 did not change the tense |
| F11 to F15 | Added | F11 to F14 are misses on the 2029-12-31 record, and F15 arose on 2030-03-31, inside the records |
| F11, F13, F14 | Kept after the POA&M update, with each route changed to reopening the closed item | The 2030-04-15 correction to POAM-2028-002 is credited, but no closure meets its own terms or cites an existing record |
| CP-7, CP-10, CM-6, SI-2, SA-11, RA-7 | Changed from S to OTS | Findings F11 to F15 |
| CP-9 | Kept S, on a new basis | The backups were built and restore-tested by 2030-04-28 |
| O1 | Revised | The AO extended and ratified the authorization, and a second request is pending |
| O2, O3, O4 | Kept | Unchanged in the records |

The branch states its misses plainly. Each of F11 to F14 was visible on the record the first issue used, and the SAR had found most of them three months earlier.
