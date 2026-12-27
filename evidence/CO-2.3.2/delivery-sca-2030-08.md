# SCA-2030-08: The Reissued RAR, ASR-2030-02-F01, the ASR-2030-03 Findings, Amendment 1, Nine Closures, and the ATO Recommendation

> **Notional system.** KESTREL is fictional. This record shows what an assessor's answers to a program's open requests before an ATO decision hold.

| Field | Value |
|---|---|
| Party | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti (notional) |
| Assessors | Anselm Varga, cloud and identity, and Imogen Thrale, data center and fleet (both notional) |
| Record date | 2030-08-28, on the demo clock |
| Delivered to | The government AO and Marcus Oyelaran, ISSM |
| Answers | The C13 request of 2030-07-17, the C14 account sent 2030-07-15, the ASR-2030-03 filings of August, the T5 requests of 2030-07-01, 2030-07-11, and 2030-07-25, and the closures sent since 2030-07-01 |
| Basis | The repository as it stands on 2030-08-28, with the POA&M check run that day. No live system was examined and no person was interviewed |
| Also delivered | RAR-2029-01 Revision 1 (`rar-2029-01-r1.md`), and a re-furnished copy of SAP-2029-01-R1 with its cover note |

## 1. Summary

| No. | Item | Result |
|---|---|---|
| 1 | RAR-2029-01 reissued, C11 item 2 | Delivered today, 35 days late. AGG-1 falls to Moderate at 2 x 5, and the aggregate is Moderate under stated scope limits |
| 2 | ASR-2030-02-F01 | Retired, effective today. All six terms are met, term 4 in substance |
| 3 | ASR-2030-03-F01 | Retired, effective today |
| 3 | ASR-2030-03-F02 | Retired, effective today. A wider gap the program's own record disclosed becomes ASR-2030-04-F02 |
| 3 | ASR-2030-03-F03 | The board's decision is accepted. The finding stays open until the security workspace is linked to its key, due 2030-10-31 |
| 4 | Concurrence with Amendment 1 under T5 | Given today for all five changes, effective from 2030-06-27. It is eight weeks late |
| 5 | Nine closures | Eight accepted. POAM-2028-005 declined |
| 6 | Recommendation to the government AO | Authorize with conditions, after the AO decides how ruling 3 applies to the ten unmodeled products |

This record raises three new findings. ASR-2030-04-F01 is Medium, due 2030-09-30. ASR-2030-04-F02 is Medium, due 2030-09-30. ASR-2030-04-F03 is Low, due 2030-09-30.

## 2. Scope and Method

The branch read each record the program sent since 2030-07-01, and each record those records cite. It read `tools/poam/poam.yaml`, `tools/risk/register.yaml`, `threat-models/register.yaml`, and the open board conditions as they stand today. It ran `tools/poam/check.py`, which passed with 51 items, 23 of them open.

The method is examination of the records alone. As in earlier deliveries, an artifact a record marks Notional counts as present, as the record describes it. A record that cites another record counts only if the cited record exists and agrees.

## 3. Item 1: RAR-2029-01 Revision 1

The branch delivers RAR-2029-01 Revision 1 with this record, in `rar-2029-01-r1.md` and its data. The aggregate residual risk is now Moderate, and AGG-1 rates 2 x 5 in the flight safety and keys tier.

The revision holds only for a scope that keeps out every AI use case, both agents, and the four components CCB-2027-209 named. It also needs the AO to decide how ruling 3 applies to the ten products POAM-2028-004 leaves unmodeled. Section 9 sets out that question.

The reissue was due on 2030-07-24, and the ISSM asked on 2030-07-15 whether the branch could meet the date. The branch did not answer, and it did not report the slip to the AO under SAP-2029-01-R1. Section 11 records both misses.

## 4. Item 2: ASR-2030-02-F01

The branch read the C14 account (`evidence/CO-2.2.3/c14-reverification-account.md`), the three ISSO records it cites, and both June records. It also read POAM-2030-028 and ran the POA&M check.

| Term | What the branch found | Met |
|---|---|---|
| 1. One account by 2030-07-15 | Filed 2030-07-14. It names Kendra Voss for POAM-2030-004 on 2030-07-08 and Priya Raman for POAM-2030-011 on 2030-07-09 | Yes |
| 2. Each record dated on the day of the work | The three records are dated 2030-07-08, 2030-07-09, and 2030-07-10, and each states the date it was performed | Yes |
| 3. Supersession lines | Both June records carry a line dated 2030-07-14 that points to the account and keeps the rest as written | Yes |
| 4. Tomás Herrera's confirmation | He confirms he re-verified neither closure. He discloses that he first verified POAM-2030-004 on 2030-04-30 | In substance |
| 5. The register agrees | POAM-2030-028's milestones name the same two ISSOs, and the POA&M check passes | Yes |
| 6. The second closure | Priya Raman's record shows the March closure of POAM-2030-011 as one that does not stand, reopened on 2030-06-30 | Yes |

**Term 4.** The term asked Tomás Herrera to state that he verified neither closure. He cannot state that for POAM-2030-004, and he said so. The term's purpose was a confirmation independent of both re-verifications, and he took no part in either. The branch therefore treats term 4 as met in substance.

**His verification of 2030-07-29.** Tomás Herrera verified POAM-2030-011's new closure against the kube-bench extract (`evidence/DI-3.2.4/poam-2030-011-verification-2030-07.md`). That act came after his confirmation and is a separate closure, so it does not reopen term 4. It does mean all three ISSOs have now verified some closure of POAM-2030-011, as observation O-3 states.

**Result.** The branch retires ASR-2030-02-F01, effective 2030-08-28. The branch read the account 32 working days after the ISSM sent its paths, against the ten it promised.

## 5. Item 3: The ASR-2030-03 Findings

| Finding | What the program filed | Result |
|---|---|---|
| F01, the monthly vendor access review, AC-2, Low | A dated statement for each month from 2029-07 to 2030-06, built from the group exports, and the July and August reviews filed on 2030-07-29 and 2030-08-26 (`evidence/ID-1.2.6/vendor-reviews-2029-07-to-2030-08.md`) | Retired. The filing is the corrective action the finding named |
| F02, the StorageGRID audit, AU-12, Medium | The source connected on 2030-08-12, a dated sample of 2030-08-20 in the storage index, and CCB-2027-214 recording the grid built (`evidence/DI-3.3.3/storagegrid-audit-collection-2030-08.md`) | Retired. `infra/splunk/check.py` now counts the object store as configured |
| F03, the security workspace keys, SC-28(1), Low | CCB-2027-211 of 2030-08-12 chose a dedicated cluster under a `security-workspace` key, recorded in KMP 1.12.3, with POAM-2030-040 carrying the build (`evidence/GV-5.7.3/asr-2030-03-f03-workspace-key.md`) | Decision accepted. Open until the link is shown, due 2030-10-31 |

The AC-2 and AU-12 results in year-1-2029 stay as delivered on 2030-07-24. The year-2-2030 and later cycles determine them again from these records.

F02's record discloses a wider gap. The forwarders' host firewall opened only 6514, so the listeners on 6515 to 6519 were closed at the host. That gap is ASR-2030-04-F02 below, and it does not keep F02 open.

## 6. Item 4: Concurrence With Amendment 1 to ROE-2030-01

The branch concurs in writing with all five changes in Amendment 1 (`evidence/AP-3.5.1/roe-2030-01-amendment-1.md`), effective from the ISSM's approval of 2030-06-27. The branch raises no objection to any change, so no testing under T5's term would have stopped.

| Change | Concurrence | Note |
|---|---|---|
| 1. Only KESTREL's own addresses, and the KESTREL side of each interconnection | Concur | The ten far sides the ISSM listed stay untested. T6 asks Tern Point to confirm that list, and Tern Point answers for itself |
| 2. No knowing target of a deception asset, and a touch recorded as a detection result | Concur | The HT-11 touch of 2030-07-02 was handled as the change states |
| 3. An inert marker, and a blocked digest for any signed artifact | Concur | Neither path succeeded, so no digest needed a block |
| 4. CUI under the branch's subcontract, returned or destroyed within 30 days, certified to the lead assessor | Concur | No certificate from Tern Point has reached the branch by this record's date |
| 5. The window of 2030-07-01 to 2030-07-11, and the report by 2030-07-19 | Concur | The report arrived on 2030-07-19 |

The lead assessor's return of the signed amendment on 2030-06-27 was not this concurrence, as the AO found. This record is the concurrence. It comes eight weeks after the 2030-07-03 date in T5, and after three written requests.

**The branch's reading of PT-2030-01 for CA-8.** The AO judges whether the test counts, with the branch. The branch reads it as counting toward CA-8 and CA-8(1) for 2030 on the internal paths TP-01 to TP-08. Tern Point worked under the branch's subcontract, outside the program, which meets CA-8(1), as ruling 4 already found.

The external perimeter block does not count as a test from an untrusted origin, because of observation O-01. The branch recommends that PT-2030-02 in December re-run the perimeter block from an address outside every trusted range. The pentest check already fails an engagement whose block falls inside one.

## 7. Item 5: The Closures

| Item | Verified by | Result | Reason |
|---|---|---|---|
| POAM-2028-002 | Kendra Voss, 2030-07-29 | Accepted | The state copy and the Arizona rebuild are recorded by date, by person, and by step (`evidence/RC-2.3.2/state-copy-and-arizona-rebuild-2030-07.md`), and `deploy.yaml` records the copy. Milestone 3 still reads done with no record behind it, which is ASR-2030-04-F03 |
| POAM-2028-005 | Kendra Voss, 2030-07-31 | Declined | The closure rests on a model re-run and a log shipper that no register shows. ASR-2030-04-F01 sets out the gap |
| POAM-2030-001 | Priya Raman, 2030-07-31 | Accepted | The test reported on 2030-07-19 and rates no finding Critical or High, so milestone 6 had nothing to close. Section 6 gives the branch's reading for CA-8 |
| POAM-2030-011 | Tomás Herrera, 2030-07-30 | Accepted | The extract holds 891 rows, one for each of 33 pools in each of 27 weeks. The verification sampled ten against the store |
| POAM-2030-023 | Tomás Herrera, 2030-07-31 | Accepted | Each built asset has a checklist or an export row, every key tier asset has its own checklist file, and each open CAT I or CAT II rule is on a POA&M item. CRI-2030-014-F02 stays the inspection team lead's to retire |
| POAM-2030-026 | Tomás Herrera, 2030-07-31 | Accepted | `tools/pentest/red-team.yaml` names the ISSM as scoping official from 2030-07-29, and `check_red_team.py` passes |
| POAM-2030-028 | Tomás Herrera, 2030-07-15 | Accepted on the branch's own examination | Tomás Herrera filed the account and then verified the closure that rests on it. The branch accepts the closure because it read the three source records itself, as Section 4 states |
| POAM-2030-029 | Kendra Voss, 2030-07-18 | Accepted | `infra/agent-tools/route_check.py` is built and the gateway test proves twelve route cases. AC-6 stays Other Than Satisfied on POAM-2030-032 |
| POAM-2030-033 | Tomás Herrera, 2030-08-24 | Accepted | The export of 2030-08-20 shows both rules closed on all 33 RHEL 9 hosts. SC-8(1) and SC-13 still rest on POAM-2030-036 |

## 8. New Findings

### ASR-2030-04-F01: POAM-2028-005's closure rests on records the repository does not show

| Field | Value |
|---|---|
| Controls | SA-15, RA-3, CA-5 |
| Severity | Medium |
| Basis | A closure whose cited records contradict it |
| Owner | Platform Team, with Jordan Ellery, PMO ISSE, for the threat model register |
| Recommended route | Reopen POAM-2028-005 |
| Due | 2030-09-30 |

**Weakness.** The funded work record says Jordan Ellery re-ran the Confluence model on 2030-07-29 and marked each of the eleven findings mitigated (`evidence/GV-5.7.3/c8-funded-work-2030-07.md`). It also says the records sit in the threat model register. The register's TM-001 entry shows its last review on 2030-07-01, which says the re-run "is that item's own work" (`threat-models/register.yaml`).

The model's risk tracking still marks PLAT-1201 to PLAT-1218 and PLAT-1220 in progress, with no entry dated after 2029-12-20 (`threat-models/models/modular-apps-repo/confluence/08-risk-tracking.yml`). The record also says Lena Marsh built a log shipper for Confluence's file logs on 2030-07-23. No Confluence file log source appears in `infra/splunk/sources.yaml`, and no shipper appears under `infra/kubernetes/confluence/`.

The rating is Medium because the addendum told the AO on 2030-07-31 that the item closed. Ruling 3 excludes any finding still open on 2030-07-31 from production scope. The branch does not find the statement false. It finds it unsupported, and the AO judges what that means under its reporting term.

**Recommended corrective action.** File the TM-001 re-run in the register and its risk tracking, with each of the eleven findings' status and date. Add the Confluence file log source and its shipper as code, with a dated sample in Splunk. Then have an ISSO outside the work verify the closure against those records.

### ASR-2030-04-F02: Five syslog listeners were closed at the forwarders' host firewall, and no record states what was lost

| Field | Value |
|---|---|
| Controls | AU-12, AU-6, SI-4 |
| Severity | Medium |
| Basis | Records that contradict each other, disclosed in the program's own record |
| Owner | Security Team, Logging Administrators, with the Platform Team |
| Recommended route | New POA&M item |
| Due | 2030-09-30 |

**Weakness.** The F02 record states that the forwarders' host firewall opened only 6514, while five listeners used 6515 to 6519 (`evidence/DI-3.3.3/storagegrid-audit-collection-2030-08.md`). `infra/endpoint/host-protection.yaml` confirms the correction of 2030-08-12. The five listeners carry Infoblox, Redfish, the APIC, the CyberArk vault, and ISE (`infra/splunk/sources.yaml`).

Other records say these sources already reached Splunk. The vendor support record says CyberArk's vault records reach Splunk (`evidence/ID-4.7.3/README.md`), and `sources.yaml` marks them configured. The vendor session detections read the CyberArk records, by that same record. No record states whether any event from the five listeners reached Splunk before 2030-08-12.

The branch rates this Medium on the record as it stands. It would be High if the CyberArk vault records never reached Splunk while the privileged access detections were counted as running.

**Recommended corrective action.** State, from each index's earliest event by source type, what reached Splunk from each of the five listeners and since when. Re-run each detection that reads those records against a test event. Open a POA&M item for any source that never arrived, and tell the branch which determinations relied on it.

### ASR-2030-04-F03: POAM-2028-002 still marks a milestone done that has no record

| Field | Value |
|---|---|
| Controls | CA-5 |
| Severity | Low |
| Basis | A gap the program's own records admit |
| Owner | Platform Team, with Marcus Oyelaran, ISSM |
| Recommended route | A correction on POAM-2028-002 |
| Due | 2030-09-30 |

**Weakness.** Milestone 3 of POAM-2028-002 reads "Rebuild one spoke in Arizona in the RC-3.3 failover exercise, done 2029-02-27". The reconciliation found no record of that rebuild, and the correction of 2030-07-25 says the same. The register still shows the milestone as done, which is the pattern ASR-2030-01-F07 found.

**Recommended corrective action.** Record a correction on milestone 3 that marks it not met and points to milestone 4 as the rebuild of record. Keep the false entry visible in the corrections list.

## 9. Item 6: Recommendation to the Government AO

The branch recommends that the government AO **authorize KESTREL with conditions**, for a shortened term of one year. The branch makes the recommendation only after the AO decides how ruling 3 applies to the ten unmodeled products.

**Why not deny.** The hands-on test reached nothing it was aimed at, the key tier's confirmations closed or were excluded, and C2 and the restore tests are shown. Every SCA cycle due by 2030-06-30 now holds a determination. The record now shows operation as well as design, which is what the AO found missing on 2030-05-31.

**Why not authorize without conditions.** Two confirmed weaknesses were exploited again with no detection, and one of them replays from outside. The branch found a logging gap of unknown length on privileged session records. POAM-2028-005's closure is not supported. No AI use case is certified.

**Ruling 3.** The ten products are GitLab, Artifactory, Dependency-Track, Jira, Splunk, CyberArk, Keyfactor, Panorama, Pomerium, and Ansible Automation Platform. Excluding them leaves no system to authorize, and keeping them in conflicts with the ruling. The AO may instead hold each product in scope under a dated condition to clear its gate under POAM-2028-004. RISK-2028-003 is Moderate in the mission data tier, which allows the AO to accept it for that period.

**Components to exclude from production scope.**

1. Every AI use case and both agents, until each holds a Certification to Field record and, for the agents, a granted acceptance.
2. The model withdrawal job, the spare aircraft, fleet restoration, and the onboard runtime, until CCB-2027-209's four open conditions close.
3. Confluence, until ASR-2030-04-F01 is answered, since ruling 3 excludes its findings still open.

**Conditions the branch recommends.**

| No. | Condition | Owner | Due |
|---|---|---|---|
| A-1 | The AO's decision on ruling 3 for the ten products, with each gate review dated | The government AO, on the ISSM's request | Before the ATO takes effect |
| A-2 | R1-1 to R1-4 of RAR-2029-01 Revision 1 | As that report names | 2030-09-26 to 2030-10-31 |
| A-3 | PT-2030-01-F01 and F02 fixed and retested in PT-2030-02 | Owen Pritchard, Platform Team lead | 2030-12-31 |
| A-4 | ASR-2030-04-F01 to F03 answered | As each finding names | 2030-09-30 |
| A-5 | The mission data tier's open live confirmations closed, or each component excluded | Ruth Castellanos, chief engineer | 2030-12-18, under POAM-2030-006 |
| A-6 | R-4 and R-6 of RAR-2029-01 as standing terms | Ingrid Solberg and Marcus Oyelaran | Standing |

If the AO keeps ruling 3 as written, the branch cannot recommend an authorization it could assess. In that case the branch recommends a further interim authorization to test, ending 2030-10-31 when POAM-2028-004's gates are due.

## 10. The 2030-Q3 Evidence Requests

The privileged access request was due to the ISSM by 2030-08-21, and this record carries it seven days late. The key request is due today. Fieldwork dates do not move.

| Cycle | The branch asks for |
|---|---|
| quarterly-privileged-2030-Q3 | The quarter's privileged vault review, every break-glass use and its after-action record, the POAM-2030-032 milestone records, and the CyberArk vault events in Splunk for July and August once ASR-2030-04-F02's statement exists |
| quarterly-keys-2030-Q3 | The KMP review records, the POAM-2030-036 milestone record of 2030-08-31, and the CNSA 2.0 status under observation O-3 of SCA-2030-06. Also the window records for five key tier confirmations, which the branch names to the ISSM by 2030-09-01 |

## 11. The Branch's Own Misses

1. The RAR reissue was due 2030-07-24. The branch did not answer the ISSM's question of 2030-07-15 and did not report the slip to the AO, as SAP-2029-01-R1 requires.
2. The T5 concurrence was due 2030-07-03. The branch did not answer three requests and gave neither concurrence nor objection for eight weeks.
3. The branch promised to read the C14 account within ten working days of 2030-07-15. It read the account on 2030-08-28.
4. The privileged access evidence request was due 2030-08-21 and goes out today.

The branch reports all four to the AO in this record.

## 12. Observations

| ID | Observation |
|---|---|
| O-1 | The C14 account of 2030-07-14 cites "the SCA's six terms in SCA-2030-07", but SCA-2030-07 is dated 2030-07-24. The repository holds no record that the terms reached the program earlier. The ISSM should add a dated line saying when the program received them |
| O-2 | The 22 key tier confirmations of 2030-07-29 rest on one table that says each owning team confirmed on the live system. No record of any single window is cited by path. The branch samples five under R1-1 |
| O-3 | Kendra Voss, Priya Raman, and Tomás Herrera have each now verified a closure of POAM-2030-011. Any later re-verification of that item needs a verifier outside all three |
| O-4 | The POAM-2030-011 verification states it was performed on 2030-07-29 and sent that day, but verifies the item complete on 2030-07-30 |
| O-5 | The F03 record dates its three steps 2030-09-15, 2030-10-15, and 2030-10-31. POAM-2030-040 dates two milestones 2030-09-30 and 2030-10-31. One of them should be corrected |
| O-6 | POAM-2030-026 closed on 2030-07-31 on a plan paragraph the board approved only on 2030-08-27, as AI/ML Security Plan 1.14 under CCB-2027-213. The register change of 2030-07-29 stood alone until then |
| O-7 | The Arizona rebuild read the hub's outputs from the copied state and did not build a hub in Arizona. The November exercise should show a spoke running with US Gov Virginia unreachable |
| O-8 | The AI red team still runs under contract C28, whose provider never delivered PT-2029-01, and RT-2029-01 still reads scheduled for a 2029 window |

## 13. What This Record Does Not Decide

This record closes no POA&M item and opens none. The program enters each result, each new finding, and the declined closure in its own registers. The ATO, ruling 3, and whether the addendum is complete are the government AO's to decide. Tern Point Security Testing answers separately for its certificate and its T6 statement.
