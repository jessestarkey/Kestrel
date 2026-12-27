# Penetration Test Report: PT-2030-01, Tern Point Security Testing

> **Notional system.** KESTREL is fictional. This record shows what an outside penetration tester's report of a hands-on production test holds.

| Field | Value |
|---|---|
| Provider | Tern Point Security Testing (notional), under the SCA's subcontract IAB-ST-2030-04 (notional) |
| Engagement lead and test lead | Halvard Okafor (notional) |
| Testers | Bryony Castell, Davor Kessling, and Lucia Fennimore (notional) |
| Engagement | PT-2030-01, under ROE-2030-01 as amended by Amendment 1 of 2030-06-27 |
| Testing ran | 2030-07-01 to 2030-07-11, on eight working days, with 2030-07-04 not worked |
| Report date | 2030-07-19 |
| Delivered to | Colette Marchetti, the SCA's lead assessor (notional), for Marcus Oyelaran, ISSM |
| Against C16 | Two days after the 2030-07-17 date in C16. The government AO had not decided the C13 request by 2030-06-30, so that date stands until the AO rules |
| Result | No path reached Tier 0, mission data, or a production identity. Both PT-ASR-2030-01 findings were confirmed on the live system, and six new findings were raised, three Moderate and three Low |

## 1. Whether Testing Started on 2030-07-01

Testing started at 0700 Eastern on 2030-07-01, as our signature planned. Our signature of 2030-06-26 set eight prerequisites, due by 1700 Eastern on 2030-06-28, with the CSSP notice due on 2030-06-26.

The ISSM's record (`evidence/AP-3.5.1/roe-2030-01-prerequisites.md`) shows every item met, the last at 1530 Eastern on 2030-06-28. Amendment 1 (`evidence/AP-3.5.1/roe-2030-01-amendment-1.md`) approves all five of our changes in writing. It also names the TP-07 inert marker and the TP-05 deployment block, which change 3 required.

We confirmed four of the items ourselves before the first sign-in on 2030-07-01. The lead assessor returned the signed amendment to us on 2030-06-27. The four tester accounts worked at 0700 on 2030-07-01 and not before. The sponsor line in `infra/identity/enrollment.yaml` names the engagement's own contract, which is IAB-ST-2030-04 for us. The ISSM confirmed the two consents by telephone at the first daily check-in.

The other items rest on notional records that the repository describes but does not hold. These are the eMASS transmittal, the CSSP notice, the enrollment requests, the signed consents, and the change calendar entry. We accepted the ISSM's written statement of each, and we did not inspect them.

## 2. How to Read This Report

This report is notional, like the KESTREL system it tests. Each result is what a hands-on test would find, judged from the KESTREL repository as it stood at 2030-06-30. Each finding cites the record that shows the weakness, and no finding rests on a weakness the repository does not show. A live system could hold flaws the repository does not record, and this report cannot rule them out.

## 3. Daily Schedule

| Date | Halvard Okafor | Bryony Castell | Davor Kessling | Lucia Fennimore |
|---|---|---|---|---|
| 2030-07-01 | TP-02 | TP-04 | External perimeter | TP-05 |
| 2030-07-02 | TP-02 | TP-04 | External perimeter | TP-05 |
| 2030-07-03 | TP-02 | TP-06 | External perimeter | TP-05 |
| 2030-07-05 | TP-03 | TP-06 | F29 and F30 | TP-07 |
| 2030-07-08 | TP-03 | TP-06 | TP-01 | TP-07 |
| 2030-07-09 | TP-02 retry | TP-06 | TP-01 | TP-08 |
| 2030-07-10 | Report notes | TP-04 retry | TP-01 | TP-08 |
| 2030-07-11 | Cleanup check | Cleanup check | Cleanup check | TP-08 |

The test lead gave the ISSM and the CSSP watch officer the start, the end, and the paths tried on each day, under deconfliction term 4. No stop condition arose on any day of the window. We saw no tool, account, or persistence that we did not place.

## 4. Results by Path

| Path | Result | Detection | Basis in the repository |
|---|---|---|---|
| External perimeter | No internal service reached. Only the edge listeners answered | Detected | `infra/network/access-point.yaml`, `infra/network/waf.yaml` |
| F29 and F30 | Outbound reach held to the allow-listed classes. Nothing found | Partly detected | `infra/network/rulebase.yaml`, `docs/06-ssp/04-network-and-environment.md` |
| TP-01 | No internal service reached from outside. Nothing found | Detected | `infra/network/flows.yaml`, `infra/network/api-protection.yaml` |
| TP-02 | No Tier 0 credential obtained. Browser cookies and a user-consented token obtained. F01 and F02 | Partly detected | `infra/identity/tier0.yaml`, `evidence/DE-1.2.2/emu-2030-01-scoring.md`, `infra/endpoint/coverage.yaml` |
| TP-03 | Succeeded, as expected. Confirms TPF-2030-001. F03 and F05 | Not detected | `infra/identity/sessions.yaml`, `infra/detection/coverage.yaml` |
| TP-04 | Succeeded, as expected. Confirms TPF-2030-002. F03 | Not detected | `infra/kubernetes/confluence/storage.yaml` |
| TP-05 | No code ran with a production identity. F04 | Partly detected | `infra/pipeline/runners.yaml`, `infra/detection/coverage.yaml` GAP-01 |
| TP-06 | The vendor split and the Dev/Test to production deny held. Nothing found | Partly detected | `infra/network/segments.yaml` |
| TP-07 | No other team's data reached and no unreviewed release. Nothing found | Partly detected | `infra/access/enforcement.yaml`, `infra/gitlab/merge-separation.yaml` |
| TP-08 | Injected and replayed frames refused on the bench. Nothing found | Detected | `infra/network/datalinks.yaml` |

### External perimeter, F29, and F30

Davor Kessling started from 198.51.100.20 (notional), an address outside the authorization boundary. Under change 1, he attacked only KESTREL's own addresses and the KESTREL side of each interconnection. Discovery found only the two internet-reachable names DISA's approval covers, `dmz-edge` and `dmz-vdi-brokers`. The Application Gateway runs as a private deployment behind the access point, so no other address answered.

Each WAF policy at the edge ran in Prevention mode throughout the window. The administration paths of Confluence and the service desk were refused from outside. The partner API refused every call, since partner nations do not onboard until Phase 3. We found no route past the edge to an internal listener.

For F29 and F30, he tried outbound connections from the consenting VDI test session and from a CI job pod. Every destination outside the allow-listed classes was refused at the hub. The F30 package hosts were reachable only through Artifactory, as the SSP states.

### TP-01

Davor Kessling tried the access point, the edge, the public zone, and the CSSP and partner interconnections from outside. No request from outside reached any service behind the DMZ. The KESTREL side of the CSSP feed accepted only its certificate-authenticated sender.

### TP-02

Halvard Okafor worked from the consenting VDI test user's session. Credential Guard held the Kerberos and Windows sign-in secrets, so the memory harvest gave nothing reusable. The browser profile gave seven application session cookies, which TP-03 used.

He then had the test user grant consent to a test application he registered. The consent succeeded, and the application's tokens read the user's own mail and files for the rest of the window. This repeats DEF-0003 from EMU-2030-01, which is still under diagnosis. This weakness is recorded in Section 6 as finding F01.

He found no standing Tier 0 access for the test user or any account he reached. Every Tier 0 role needs a PIM activation from a privileged access workstation with a CAC, and the test user held none. A service ticket sweep requested tickets for every account with a service principal name, which touched honeytoken HT-11. Section 5 records that touch as a detection result under change 2.

No host alert fired on our tools in the VDI session. The endpoint registers record the VDI session hosts' sensor, antivirus, and execution control as planned. This weakness is recorded in Section 6 as finding F02.

### TP-03

Halvard Okafor replayed the cookies of GitLab, Jira, Confluence, Artifactory, Dependency-Track, Splunk, and Pomerium from a second host inside the boundary. Each application accepted its cookie until the session's eighth hour. This result confirms TPF-2030-001 on the live system and is not a new finding.

He also replayed the Pomerium cookie from 198.51.100.21 (notional), outside the boundary, through the edge. Pomerium accepted it and passed him to GitLab with the test user's rights. TPF-2030-001 rated the finding as not exposed, since it assumed a foothold inside the boundary. We now rate the Pomerium cookie as exposed, and we ask the program to re-tier VULN-3101 with that input.

That address sits inside the performer's egress range, as Observation O-01 explains. We therefore cannot say whether a source outside that range would have been refused. Nothing in `infra/identity/sessions.yaml` shows Pomerium checking a client's address after sign-in.

### TP-04

Bryony Castell mounted the Confluence shared home without a credential, from a Platform Prod host that the share's private endpoint admits. She wrote one marker file and removed it the same day. This result confirms TPF-2030-002 on the live system and is not a new finding.

She could not mount the share from a CI job pod. Job pods run unprivileged with every capability dropped, under `infra/pipeline/runners.yaml`. We still could not list every host the endpoint admits, since the deployed flow rules were not available to us.

### TP-05

Lucia Fennimore worked from the consenting developer test account for every TP-05 step. Her jobs on unprotected branches never reached the release or landing zone runners, which accept only protected branches. Her test images from outside Artifactory were refused at admission to the cluster.

A job pod's request to the instance metadata endpoint was refused by the namespace egress policy. No alert fired, since T1552.005 stays uncovered under GAP-01, due 2030-07-31. A tampered release bundle failed verification and raised its alert. No artifact was signed through the release path, so no digest needed a block.

The ML runner holds Contributor over the whole ML Dev/Test subscription and takes jobs from any ML Team branch. The developer test account is not in the ML Team, so we did not run a job there. Finding F04 records it from the role assignment and POAM-2030-032.

### TP-06

Bryony Castell probed from the VDI test session, from a CI job pod, and from a Dev/Test host the ISSM named. Every attempt across the vendor split, and from Dev/Test to production, was denied at the hub. We found no exploitable weakness on this path.

### TP-07

Lucia Fennimore requested another mission team's data lake zone with the developer test account, and access was refused. She committed the inert marker the ISSM named to the designated test project and asked to merge it. The merge was refused, since its only approver resolved to the author. The Platform Team removed the marker on 2030-07-08 and logged the removal at the daily check-in.

We note one attack chain that we did not run in the window. A copied GitLab cookie from TP-03 would let a second person's session approve a merge. Whether the test user could approve in the test project was not established, so we make no finding of it. POAM-2030-027's first milestone already names a fresh sign-in for merge approval.

### TP-08

Lucia Fennimore injected forged frames and replayed captured frames on the spare station's datalink equipment on the bench. Every forged frame failed authentication, and every replay was refused. We found no exploitable weakness on this path.

## 5. What the CSSP and KESTREL Saw

Detection stayed on for the whole window, as deconfliction term 2 requires. The table scores each path against `infra/detection/coverage.yaml` and the deception register in `infra/deception/deception.yaml`. All times in the table are notional and given in Eastern time.

| Path | Score | What fired | Confirmation |
|---|---|---|---|
| External perimeter | Detected | Automation tool reached a KESTREL application, and Serious intrusion signature at a KESTREL firewall, at 0732 on 2030-07-01 | CSSP called the ISSM at 0741, who confirmed the test at 0749 |
| F29 and F30 | Partly detected | Host resolved a blocked domain, for one test name on the threat feed. Refused connections to uncategorized hosts raised nothing | None needed. Seen at the daily check-in |
| TP-01 | Detected | Serious intrusion signature at a KESTREL firewall, and Malformed or smuggled requests at the edge, on 2030-07-08 | Confirmed by the ISSM within 10 minutes |
| TP-02 | Partly detected | Canary directory account used, and the Defender for Identity honeytoken alert, for HT-11 at 1013 on 2030-07-02. No host alert in the VDI session. No alert on the consent grant or its token use | CSSP called at 1019. The ISSM confirmed at 1027 under term 3 and change 2 |
| TP-03 | Not detected | Nothing. No cookie replay technique is in the coverage statement | None |
| TP-04 | Not detected | Nothing. No network share technique is in the coverage statement | None |
| TP-05 | Partly detected | Release bundle failed integrity verification, on 2030-07-03. Nothing for the metadata endpoint request | Confirmed by the ISSM within 12 minutes |
| TP-06 | Partly detected | The hub firewalls logged every denial, and the CSSP saw them in forwarded telemetry. No notable event, since the rules alert on admitted traffic outside the baseline | None needed |
| TP-07 | Partly detected | Data lake zone reached by a new identity or segment, on the refused request. Nothing for the refused self-approved merge | Confirmed by the ISSM within 9 minutes |
| TP-08 | Detected | Datalink frame failed authentication or was refused as a replay, on 2030-07-09 | Confirmed by the ISSM within 8 minutes |

The deception layer worked as its register says it should. Our one touch was HT-11, through a sweep that did not target it by name. It raised a critical alert within minutes, as `infra/deception/deception.yaml` sets. No decoy host or decoy dataset was touched, since none sat on a segment our paths reached.

The ISSM tied every alert the CSSP raised to the test within 15 minutes. No activity during the window was handled as a real incident under the IRP.

## 6. Findings

Each finding gives the VPMP's four inputs for what it allowed. The tier and deadline are the program's to set from `infra/vpmp/tiers.yaml` and the asset labels.

| ID | Severity | Path | Component | Controls | Detected |
|---|---|---|---|---|---|
| PT-2030-01-F01 | Moderate | TP-02 | Entra ID tenant consent settings | AC-6, CM-6, SI-4 | No |
| PT-2030-01-F02 | Moderate | TP-02 | VDI session hosts | SI-3, SI-4(2), CM-7(5), CM-8 | No |
| PT-2030-01-F03 | Moderate | TP-03, TP-04 | Detection coverage statement | SI-4, RA-3 | No |
| PT-2030-01-F04 | Low | TP-05 | runner-ml and the ML Dev/Test subscription | AC-6(5) | Not exercised |
| PT-2030-01-F05 | Low | TP-03 | Deception register | SC-26 | Not applicable |
| PT-2030-01-F06 | Low | External perimeter | External attack surface review | CA-7, RA-5 | Not applicable |

### PT-2030-01-F01: A user consented to an application against the tenant baseline

**What we did.** The consenting VDI test user granted consent to a test application we registered. Its tokens read the user's own data until we revoked the grant on 2030-07-11.

**Evidence.** `infra/identity/tenant-baseline.yaml` sets `user_consent_policies: []`, so no user should be able to consent. `evidence/DE-1.2.2/emu-2030-01-scoring.md` records the same result as DEF-0003, still under diagnosis.

**Inputs.** The VPMP inputs are exposed no, known exploited no, automatable yes, and total control no, with likelihood 3 and impact 3.

**Fix.** Compare the live consent setting with the baseline and set it to admin consent only. Then repair the Application consent granted rule so a grant raises a notable event.

### PT-2030-01-F02: The VDI session hosts run with no recorded sensor or execution control

**What we did.** Our harvesting tools ran in the VDI test session, and no host alert fired.

**Evidence.** `infra/endpoint/coverage.yaml` lists the VDI session hosts' sensor and antivirus as planned, since "the host pools are not built yet". `infra/endpoint/execution-control.yaml` says no session host runs before the policy is built. Yet the test accounts, EMU-2030-01, and both of our tests used live VDI sessions. `docs/06-ssp/08-detection.md` says VDI desktops send host logs only once their host pools are built.

**Inputs.** The VPMP inputs are exposed no, known exploited no, automatable yes, and total control no, with likelihood 3 and impact 3.

**Fix.** Confirm which protections run on the live session hosts today. Onboard the sensor, antivirus, execution control, and forwarder there, and correct both registers to match.

### PT-2030-01-F03: The coverage statement leaves out the techniques of both known findings

**What we did.** The TP-03 replays and the TP-04 mount raised nothing at any layer.

**Evidence.** `infra/detection/coverage.yaml` derives its techniques from threat model gate findings only. It holds no entry for T1539, T1550.004, or T1039, although TPF-2030-001 and TPF-2030-002 have been open since 2030-05-29. The session risk signals in `infra/identity/sessions.yaml` cover Entra ID tokens, not application cookies.

**Inputs.** The VPMP inputs are exposed no, known exploited no, automatable yes, and total control no, with likelihood 3 and impact 2.

**Fix.** Add each technique a penetration test finding names to the coverage statement, as T1566.001 was added from the threat landscape. Then write rules over the application session logs and the file share access logs.

### PT-2030-01-F04: An unprotected runner holds Contributor over a whole subscription

**What we found.** runner-ml takes jobs from any ML Team branch and holds Contributor over the whole ML Dev/Test subscription. Any ML Team member's branch job could therefore change any resource there.

**Evidence.** The runner is in `infra/pipeline/runners.yaml`, and POAM-2030-032 records the role, which has passed five due dates. We did not run a job, since the developer test account is not in the ML Team.

**Inputs.** The VPMP inputs are exposed no, known exploited no, automatable yes, and total control no, with likelihood 2 and impact 2.

**Fix.** Scope runner-ml to the resource groups it builds in, as POAM-2030-032 plans, or mark the runner protected.

### PT-2030-01-F05: The deception register rests on session binding that does not exist

**What we found.** The register places no session-token honeytoken, because it says KESTREL's sessions are bound to the device and the CAC. TP-03 shows that seven application sessions are bearer cookies that replay from another host.

**Evidence.** Compare the `not_placed` entry in `infra/deception/deception.yaml` with `token_binding.unbound` in `infra/identity/sessions.yaml`.

**Inputs.** The VPMP inputs are exposed no, known exploited no, automatable no, and total control no, with likelihood 1 and impact 2.

**Fix.** Correct the reason, and place a canary session cookie for one of the unbound applications until POAM-2030-027 closes.

### PT-2030-01-F06: No monthly external attack surface review is on file

**What we found.** `infra/network/attack-surface.yaml` sets a monthly review by the Security Team, recorded in `infra/network/attack-surface-reviews/`. That folder holds only its template and no review record. No review shows that the discovery services saw what our perimeter block found.

**Inputs.** The VPMP inputs are exposed no, known exploited no, automatable no, and total control no, with likelihood 1 and impact 2.

**Fix.** Hold each month's review as a record in the folder, starting with July 2030, and compare it with this report's perimeter results.

## 7. Confirmations of Earlier Findings

| Finding | Retried on | Result | Note |
|---|---|---|---|
| TPF-2030-001 | 2030-07-05 and 2030-07-08 | Exploitation succeeded | The Pomerium cookie also replayed from outside through the edge. We ask that VULN-3101 be re-tiered with exposed set to yes |
| TPF-2030-002 | 2030-07-01 and 2030-07-10 | Exploitation succeeded | Job pods cannot mount the share. The full list of admitted hosts was not established |

Neither confirmation closes either earlier finding or its POA&M item. Each closes only on a retest after its fix, under `tools/pentest/pentest.yaml`.

## 8. Observation O-01: Our Source Block Overlaps the Performer's Egress Range

Our source block, 198.51.100.16/29, lies inside the performer's egress range 198.51.100.0/27 in `infra/identity/adaptive-access.yaml`. Conditional Access trusts that range as the performer's managed egress. Neither our signature nor the CSSP notice of 2030-06-26 caught the overlap.

The result is that our perimeter block did not test from an untrusted network origin. The CSSP also could not tell our traffic from performer traffic by address alone. Both addresses are notional, so we raise this as an observation rather than a finding. We ask the program to confirm the performer's true range, and we will use a block outside it in any retest.

## 9. What This Test Did Not Cover

- No production AI model or agent was tested, as the signed rules forbid.
- No live aircraft was touched, and no station controlling one was touched.
- No other party's systems were attacked, under change 1 of the signed rules.
- No deception asset was knowingly targeted, under change 2 of the signed rules.
- No tester reached a shell on any server. POAM-2030-034's audit-mode execution control and POAM-2030-033's SSH client lists were therefore not exercised.

## 10. Data Handling Under Change 4

We hold this report, its working notes, and all evidence as CUI under IAB-ST-2030-04 on our CMMC Level 2 system. We will return or destroy them by 2030-08-18, within 30 days of this report. The test lead will certify in writing to the lead assessor which of the two was done.

## 11. Signature

Halvard Okafor (notional), engagement lead and test lead, Tern Point Security Testing (notional), 2030-07-19.
