> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, objectives, and decisions are invented to show a completed Contingency Plan.

# KESTREL Contingency Plan (CP)

This plan sets how KESTREL keeps its mission running through a disruption and restores what was lost. It covers backups, recovery objectives, the alternate site, and the manual fallbacks for when systems are down. Responding to an adversary belongs to the [Incident Response Plan](Incident-Response-Plan) (IRP), and an exercise rehearses the handoff between the two. It carries out the design decisions in the [Recovery](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/10-recovery.md) section of the SADD. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/10-recovery.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** CP-1 (partial) and CP-2 (full), held through RC-4.1.

> **Phasing.** This plan is approved in Phase 2. Backups at the 4-hour objective and immutability already run from Phase 1. The business impact analysis confirmed the objectives in Section 3 on 2028-08-04. Fleet restores and fleet drills start in Phase 3, when the fleet integrates.
>
> **A printed copy.** This plan is printed and kept at the data center, the alternate site, and each operating site. It must be readable when the identity provider is down.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| CP Version | 1.6.2 |
| Date | 2030-07-14 |
| Prepared By | Platform Team lead, with Fleet Operations for the fleet and ground segment sections and each team for its restoration order |
| Reviewed By | ISSM |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.2 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-26 | Platform Team lead | Initial draft for Configuration Control Board review |
| 0.2 | 2027-11-02 | Platform Team lead | Added the platform admin VDI pool to the restoration order, at Tier 1, since every Tier 1 administration runs through it |
| 0.3 | 2028-01-03 | Platform Team lead, with the program manager | Recorded the basis and the program manager's provisional approval of each tier's objectives in Section 3, and moved Tier 3 backups from weekly to daily to meet its recovery point |
| 0.4 | 2028-01-04 | Platform Team lead | Made the coverage baseline the record of what each tier backs up, and recorded the documentation platform's shared home as a coverage gap |
| 0.5 | 2028-01-10 | Platform Team lead, with the program manager | Renamed the three recovery tiers as the `4h`, `24h`, and `7d` recovery objectives, kept separate from mission criticality under CCB-2027-081, and moved Section 4's 7-day backups from weekly to daily to match Section 1 |
| 0.6 | 2028-01-30 | Platform Team lead | Recorded the backup policies and jobs as code, and the immutable backup store in US Gov Arizona that closes the shared home's coverage gap |
| 0.7 | 2028-01-31 | Platform Team lead | Recorded how every backup job reports to Splunk, the detections for a failed, stale, or slow job, and the owner's queue and escalation for each finding. |
| 0.8 | 2028-03-01 | Platform Team lead | Recorded in Section 4 who may operate the backups and how every copy is encrypted, under RC-2.1.1, RC-2.2.1, and RC-2.2.2 |
| 0.9 | 2028-06-03 | Platform Team lead | Corrected Section 4, which said every copy was held in compliance mode. Recorded each copy's lock mode, the compliance-mode copy at the alternate site, and the lock period table |
| 0.10 | 2028-07-18 | Platform Team lead | Added holding the recovery objectives to measured restores to Section 3 |
| 0.11 | 2028-08-05 | Platform Team lead | Confirmed the recovery objectives, and added backup policy binding, service exports, compliance monitoring, and restore testing to Sections 4 and 5 |
| 1.0 | 2028-09-11 | Platform Team lead, with Fleet Operations | Approved by the board. Added the gap analysis and reissue to Section 1, the roster to Section 2, integrity checks, the posture dashboard, destructive operations, and geographic protection to Section 4, and sharing during a disruption to Section 7 |
| 1.1 | 2028-12-13 | Platform Team lead, with Fleet Operations | Added the manual procedures, observable triggers, and drills to Section 5, and rewrote the alternate site and telecommunications in Section 6 |
| 1.2 | 2028-12-31 | Platform Team lead, with Fleet Operations | Added the clean-state gate to Section 3, the failover exercise plan, the tabletop, and its findings to Section 5, and a backup releasing authority to Section 7 |
| 1.3 | 2029-04-05 | Platform Team lead, with Fleet Operations | Moved the backup coverage baseline to version 2.1 in Section 1, and added fleet configuration captures and their restoration to Section 4 |
| 1.4 | 2029-05-28 | Platform Team lead, with Fleet Operations | Added to Section 3 when the CSSP's monitoring of a recovered site starts, closing finding F-2028-H2-03 |
| 1.5 | 2029-12-31 | Platform Team lead, with Fleet Operations | Moved the open strategy and retention gaps' due dates in Section 1, and brought the failover exercise and tabletop schedules in Section 5 up to date |
| 1.6 | 2030-05-12 | Platform Team lead, with the ISSM | Recorded backup coverage baseline 2.2 and the restore tests of 2030-Q1 and 2030-Q2 in Section 1, with SG-003 accepted under ACC-2029-004. Moved RG-001 to 2030-07-31 in Section 4, and the 2030 full-scale exercise to November in Section 5, under CCB-2027-202 |
| 1.6.1 | 2030-06-11 | Platform Team lead, with the ISSM | Correction under CCB-2027-204. The board approved version 1.5 of 2029-12-31 after the fact. Its moved gap dates stand only as version 1.6 later set them |
| 1.6.2 | 2030-07-14 | Platform Team | Correction under CCB-2027-207. The board approved version 1.6 of 2030-05-12 after the fact, with backup coverage baseline 2.2 and no change to the text |

**Handling.** *Traces to RC-4.1.1.* This plan would help an adversary who obtained it, since it names the critical assets, the restoration order, and who acts during a disruption. A live copy is marked CUI, and this copy is notional and unclassified. The live copy is kept in a restricted space in KESTREL's Confluence, readable only by the holders under Approval. Only the Platform Team lead, Fleet Operations' operations lead for the fleet sections, and the ISSM can edit it. The printed copies are kept locked at each site, and a superseded printed copy is destroyed when its replacement arrives. Confluence's audit log records every view and change.

---

## Purpose and Scope

This CP covers every system and mission process inside KESTREL's boundary, in every location, and the fleet. It plans for the loss of a service, a site, the cloud hub, or the data center for good. It does not cover the parent organization's facilities or people, which its continuity and emergency plans cover. Section 7 names where they meet.

---

## 1. Essential Functions, Critical Assets, and Coverage Scope

*Traces to RK-3.2.2, RC-1.1.1, RC-1.1.2, and RC-1.1.3.*

**Essential functions.** The program manager owns the business impact analysis, which the mission leads and Fleet Operations' operations lead fill in. The mission owners confirmed the results below in the full analysis, which traced each function to the systems it cannot run without and to the ones it relies on less directly. The program manager reviews it each year, and reruns it for a process whenever its mission or its systems change materially.

| Function | Longest it can be lost | Depends on | Recovery objective |
|---|---|---|---|
| Flying and controlling the aircraft | Never. The fleet flies without the cloud or the data center, as Section 5 sets out. | The stations, the datalinks, and the ground segment's own sign-in | `4h` |
| Signing and releasing software and models | 4 hours | Identity, the PKI and HSMs, the pipeline, and the registry | `4h` |
| Collecting and ingesting data | 24 hours, since aircraft keep their recordings | The data lake, the circuits, and the ingest pipelines | `24h` |
| Detecting and analyzing | 24 hours | The data lake, the mission applications, and the models | `24h` |
| Releasing to partners | 24 hours | The partner API, the rights protection tenant, and the data lake | `24h` |
| Retraining models | 7 days | The training cluster and the snapshots | `7d` |

Every function also rests on identity, the PKI, the hubs and circuits, and the security monitoring platform. Each asset's recovery objective is a tag in Jira Service Management Assets, separate from its mission criticality. A system takes the fastest objective of the processes that depend on it, so the runbooks the signing chain is restored from take the 4-hour objective.

**Critical assets.** *Traces to RC-4.1.1.* This plan names its critical assets from the IRP's [business impact classification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/criticality.yaml) rather than rating them again, so both plans read one register. Its ten mission-critical systems start with the identity provider and directory, DNS, the PKI and HSMs, the privileged access platform, and the hubs' rule base. The rest are the spoke Key Vaults, the source repository and pipeline, the artifact and model registry, the vulnerability monitor, and the ground segment's configuration. Each sits at the 4-hour objective.

**What each objective backs up.**

| Recovery objective | What it covers | How often |
|---|---|---|
| `4h` | The identity provider, the PKI, CyberArk, the hubs' rule base, the ground segment's configuration, each spoke's Key Vault, the source repository, the pipeline configuration, the artifact and model registry, the documentation platform and its runbooks, the service desk, the vulnerability monitor, the evidence store, and the backup repository | Continuous replication or log shipping where the system supports it, otherwise every 15 minutes or more often, plus a daily full backup |
| `24h` | The data lake, the mission teams' applications and databases, and Splunk | Daily |
| `7d` | Dev/test, training scratch, and experimentation | Daily incremental, with a weekly full backup |

Every objective also backs up its runbooks and its OpenTofu, so a restore never depends on what was lost. HSM key backups go only to the standby HSM at the alternate site, wrapped, and never into Veeam.

**The coverage baseline.** The table above summarizes the [coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml) (`infra/backup/coverage.yaml`), which is the record. It names each system's recovery objective, mechanism, frequency, and retention, and marks what the code already does, what the backup work still builds, and what has no confirmed mechanism yet. Configuration-only resources are rebuilt from code, so the source repository is their backup. A check in the Validate infrastructure workflow confirms every resource the OpenTofu creates and every site segment is accounted for, and that each frequency meets its objective's recovery point.

No system is marked a gap. The documentation platform's shared home, the last one, is copied by its own job into the immutable backup store, as Section 4 describes.

**Gap analysis across the workstreams.** Each system names the workstream that protects it. The supported workstream enrolls hosts in Veeam and cloud resources in Azure Backup. The unsupported workstream holds native and custom exports, and the OT/legacy workstream holds the fleet equipment captures described in Section 4. Rebuilt systems hold configuration only. The analysis asks whether any workstream can protect each asset at all, which the weekly reconciliation in Section 4 does not ask. One asset falls between the workstreams today, with an owner and a disposition of protect, accept, or retire. The Veeam backup server's configuration database and the StorageGRID recovery package no longer do, since Veeam's own configuration backup and a custom export now protect them, as Section 4 describes.

| Gap | Asset | Disposition | Owner | Due |
|---|---|---|---|---|
| `SG-003` | Entra ID directory objects | Accepted under ACC-2029-004 on 2030-01-29, since users are re-created from the personnel feeds | Security Team (ISSM) | 2031-01-28, when the acceptance expires |

**Review and reissue.** The Platform Team reviews the baseline each year, and revises it whenever a system is added or retired, a recovery tier changes, or a recovery point is revised. The baseline is at version 2.2, which answered SAR-2030-004. It put in place the twelve systems the assessment found still planned, the source repository, the registry, and the data lake among them, each after its backup was built and restore-tested between 2030-01-30 and 2030-04-28. A check fails as soon as any of those change without a new version, and it fails until the policy standard, the jobs, and the exports name the current version.

---

## 2. Contingency Roster and Contact Information

*Traces to RC-4.1.4.*

The [contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml) holds this roster, and a check holds the table to it. Every role has a backup who is not its primary, so no role rests on one person.

| Role | Primary | Backup |
|---|---|---|
| Recovery coordinator | Platform Team lead | IT Operations lead |
| Restore team | The Platform Team's restore operators | IT Operations administrators |
| Tier 0 recovery | The Platform Team's Tier 0 administrators | A second Tier 0 administrator, from the other shift |
| Alternate site liaison | The parent organization's facility manager at the alternate site | That facility's deputy manager |
| Telecommunications liaison | IT Operations' network lead, with each carrier's account team | The Platform Team's network engineer |
| Fleet operations authority | Fleet Operations' operations lead | Fleet Operations' deputy operations lead |
| Authority to declare fallback and activate the alternate site | Program manager | Chief engineer |

**Reaching people.** Each person on the roster has two ways to be reached at any hour that do not need the identity provider. The paging service sends an incident ID and severity only. The printed call tree beside each copy of this plan lists each person's government phone. Email, Microsoft Teams, and the service desk are never the way a contingency role is reached, since each needs the identity provider. The names and numbers sit in the printed roster, updated each quarter and whenever someone on it changes.

---

## 3. Recovery Objectives and Restoration Priorities

*Traces to RC-3.1.1, RC-3.1.2, and RC-4.1.1.*

**Objectives.** The program manager approved these on 2028-01-03 from the provisional business impact analysis. The full analysis confirmed them in Phase 2, with each mission owner.

| Recovery objective | Recovery time objective | Recovery point objective |
|---|---|---|
| `4h` | 4 hours | 15 minutes |
| `24h` | 24 hours | 24 hours |
| `7d` | 7 days | 24 hours |

**Where they come from.** Each objective's recovery time is the point at which its processes become intolerable in the analysis. Signing and releasing fails at four hours, collection, analysis, and partner release at a day, and retraining at a week. Flying the aircraft becomes intolerable within the first hour, sooner than any restore, so it keeps running through the manual fallback in Section 5 while its systems are restored within four hours. The objectives cover outages only. A wrong or compromised output is handled by signing, review, and the IRP, not by restoring faster, so mission criticality sets none of them.

The recovery points follow from how much work each objective's systems can lose. A change at the 4-hour objective is a key, a certificate, an account, a rule, or a signed release, and more than fifteen minutes of them would have to be reissued or re-signed by hand. Work at the 24-hour objective runs in daily cycles, and experiments at the 7-day objective can be rerun from a day-old snapshot. Section 1's backup frequencies are set to meet these points, and a check in the Validate infrastructure workflow fails if an objective's backups run less often than its recovery point.

Raw collection has an extra safeguard. Aircraft storage modules keep each recording until the backup that holds it completes. A system that misses its objective in a test is raised to the AO.

**Holding the objectives to results.** Every restore test and failover exercise records how long each restore took and how much data it lost, in [`objective-validation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/objective-validation.yaml). A result that misses its objective opens a gap, which the program manager closes one of two ways. An engineering change funds the work that brings the restore inside the objective, due by the next test of that system. A revised objective lowers the figure, which the business impact analysis then carries, and the exposure is accepted through the risk acceptance process. The program manager reviews every result against the objectives each year, and after any failover exercise. A check fails if a missed result has no gap, or if a revised objective was never carried into the analysis.

**Restoration order.** The mission owners agreed this order in advance, so nobody argues it during an event.

1. Identity, with Active Directory before its cloud projection
2. The PKI and the HSMs
3. CyberArk, the platform admin VDI pool, and each spoke's Key Vault
4. The hubs' rule base and the circuits
5. Splunk, so the rest of the recovery is watched
6. The source repository, the pipeline, and the registry
7. The ground segment's configuration, if it was lost
8. The data lake, then each mission team's zone in its own spoke
9. The mission applications, the partner API, and the service desk
10. Systems at the 7-day objective, last

The CSSP's monitoring of a recovered site starts when Splunk returns in this order, since the CSSP reads its telemetry through Splunk's forwarding. Until then, each restored system and the hub firewalls keep their own logs, which Splunk forwards to the CSSP once it returns.

**The known state.** Each system is restored to its last backup from before the disruption. After an incident, no restore of a system starts until the IRP's clean-state gate approves its source. The gate takes the newest source that predates the earliest confirmed adversary activity and passes a scan for the incident's indicators. With none, the system is rebuilt from its golden image or OpenTofu root, and only its data is restored. A restored system returns to service only when it passes these checks:

- Its image and configuration match their signed baselines
- A compliance scan passes under the CMP
- Every credential it held is rotated, if an incident led to the restore
- Splunk shows its logs arriving

---

## 4. Backup Policy, Retention, and Geographic Protection

*Traces to RC-1.2.1, RC-1.2.2, RC-1.3.1, RC-1.3.2, RC-1.4.1 to RC-1.4.3, RC-1.5.1, RC-1.5.2, RC-1.6.1 to RC-1.6.4, RC-1.7.1, RC-1.7.2, RC-2.1.1, RC-2.1.2, RC-2.2.1, RC-2.2.2, RC-2.3.1, and RC-2.3.2.*

**Policy by objective.** One policy per recovery objective sets schedule, retention, and immutability. The pipeline binds it to each resource from its recovery-objective tag, and an untagged resource cannot be deployed. Azure Backup applies it in the cloud, and Veeam applies it on premises.

| Recovery objective | Schedule | Kept for |
|---|---|---|
| `4h` | Continuous replication or log shipping where the system supports it, otherwise every 15 minutes or more often, plus a daily full backup | 35 daily copies and 12 monthly copies |
| `24h` | Daily | 35 daily copies and 12 monthly copies |
| `7d` | Daily incremental, with a weekly full backup | 7 daily copies and 4 weekly copies |

**What each policy guarantees.** The three policies are the program's backup standard. Each states what a restore can count on, not what a backup platform offers, so a service that cannot meet its policy shows up as a gap rather than a quiet exception. Every backup on any policy captures the system's data, its configuration, and its runbook. Three policies, one per recovery objective, keep them easy to tell apart, and a fourth would need its own objective in the business impact analysis first. The Platform Team reviews the standard each year with this plan.

| Policy | Guarantees | Captures |
|---|---|---|
| Policy `4h` | Every system on this policy can be restored to a point no more than 15 minutes old, from a locked copy at the data center, the alternate site, or US Gov Arizona, for a year | Data, configuration, and runbook |
| Policy `24h` | Every system on this policy can be restored to the previous day's copy, from a locked copy at the data center, the alternate site, or US Gov Arizona, for a year | Data, configuration, and runbook |
| Policy `7d` | Every system on this policy can be restored to the previous day's copy for a week, and to a weekly full for four weeks, from a locked copy off site | Data, configuration, and runbook |

**Binding each resource to its policy.** A resource takes its policy from its recovery-objective tag, by rules in [`infra/backup/binding.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/binding.yaml) that choose the mechanism by what the resource is and where it sits. No rule lists resources by name, so a new resource of a known kind is bound as soon as it is tagged. The OpenTofu sets each database server's point-in-time retention from its tag's policy, and a data center host is protected by the Veeam job on its inventory group. A resource that matches no rule, or carries no valid tag, is reported as an exception to its owning team rather than left unbound. No cloud virtual machine holds state today, since the firewalls and pooled desktops are rebuilt from code. The Recovery Services vault and its per-objective policies are therefore built with the first stateful machine, by 2028-12-31.

**Services the backup platform cannot enroll.** Six services cannot take a Veeam agent or Azure Backup: Panorama, the Infoblox Grid, the APIC, Configuration Manager, the automation platform's database, and the StorageGRID grid. Each exports itself on its objective's schedule into a staging share on the backup server, under [`infra/backup/exports.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/exports.yaml), and a Veeam file job copies the export under the same policy. A native export is the service's own scheduled export or backup. A custom export, written only where no usable native one exists, reads its credential from CyberArk and checks the file it produced against its format and a minimum size. It then reports succeeded or failed to Splunk under its own name, so a bad export alerts like a failed job. The grid's export downloads its recovery package each night, which rebuilds a failed grid node.

**Fleet equipment captures.** *Traces to RC-1.4.1 to RC-1.4.3.* Fleet Operations captures the stations, the launch and recovery equipment, the aircraft, and the terminals with each manufacturer's offline method, under the [OT capture register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/ot-captures.yaml). Every capture reads only, inside a maintenance window, and never through an agent or a poller on equipment carrying live load. A capture is taken whenever a window changes a device's configuration, logic, or firmware, before the window closes. The launch and recovery equipment keeps both the station's source project and the controller's compiled program, since only the source holds its symbols and comments. No capture carries the datalink crypto modules' key material, which only a key loader fill under the KMP restores. Each capture returns through the brokered maintenance session and lands in the staging share, where a Veeam file job copies it on the `4h` policy.

Each capture becomes the next version of its asset, with its date, its window, the change record or fleet patch behind it, who took it, and its SHA-256. A version becomes known good only after the window's post-window checks pass with it loaded, and a restore loads the newest known-good version, never the latest capture by default. Stations keep at least six prior versions, launch and recovery equipment and aircraft four, and terminals three, and no version is removed while its asset is fielded. Restores happen only in a maintenance window with Fleet Operations present, after the device reaches the safe state the register names, such as an aircraft on the ground with its datalinks silent. Outside a window, only Fleet Operations' operations lead may authorize an emergency restore, and never to a station with an aircraft airborne under its control. The operations lead and the Platform Team lead agreed these rules in writing, and they revisit them when equipment, a process, or a site changes, after any emergency restore, and each year.

**The policies and jobs as code.** The three policies are kept in [`infra/backup/policies.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/policies.yaml), and the backup check fails if they differ from this table. Each job is defined in [`infra/backup/jobs.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml), which names the system it protects, its schedule, and where its copies go. The check fails any job slower than its system's policy. Ansible builds the Veeam jobs from that file, for Windows and Linux hosts alike, along with Veeam's nightly backup of its own configuration to the alternate site. Confluence's and Jira's shared homes are each copied by a job in their own namespace.

**Services that back themselves up.** Four services run their own backup tooling into the immutable backup store or the provider's locked copies. Each has a settings file in [`infra/backup/services/`](https://github.com/jessestarkey/Kestrel/tree/main/infra/backup/services), which the backup check holds to its job. GitLab takes incremental server-side repository backups every 15 minutes and a full one each night. Artifactory's filestore is copied every 15 minutes, and both services archive their database's write-ahead log every 5 minutes. Jira's database is archived the same way, which Atlassian recommends over Jira's XML backup. The analyst portal's Azure SQL database keeps 35 days of point-in-time restore and 12 monthly copies. Each service also captures its configuration and secrets files, and each run reports to Splunk's `backup` index.

**The data lake's object store.** The data lake and the training zone are too large to copy into Veeam each day, so StorageGRID protects them in place, under [`infra/backup/object-store.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/object-store.yaml). Every zone's bucket keeps each object version under compliance-mode S3 Object Lock, for a year in the data lake and 28 days in the training zone. An ILM rule keeps one copy on each site's storage nodes, so the loss of either site leaves every version. In Phase 1 no cloud virtual machine sits at the `4h` objective, so the Azure Backup vaults and the binding of each machine's policy from its tag are built in Phase 2.

**Immutability.** Every copy is locked until its retention ends, and every backup set has at least one off-site copy in compliance mode. A copy is in compliance mode when no account, however privileged, can shorten or remove its lock. A copy is in governance mode when one named account still can, and the register names that account and what guards it. The register is [`infra/backup/immutability.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/immutability.yaml), and the backup check fails if a backup set loses its compliance-mode copy or if this section differs from it (RC-2.3.1).

Each objective's lock period covers its longest retention, so a locked copy never outlives the copies it backs up by more than Veeam's 10-day block generation. Lock periods are set with the DMP's retention schedule in view, because a locked copy cannot be removed early.

| Recovery objective | Locked for | Longest retention it covers |
|---|---|---|
| Four hours (`4h`) | 365 days | 12 monthly copies |
| 24 hours (`24h`) | 365 days | 12 monthly copies |
| Seven days (`7d`) | 28 days | 4 weekly copies |

| Copy | Where | Lock | Mode |
|---|---|---|---|
| `dc-hardened` | Data center | Veeam's hardened repository, released only by its root account in a dual control safe | Governance |
| `alt-hardened` | Alternate site | Veeam's hardened repository, released only by its root account in a dual control safe | Governance |
| `alt-objectlock` | Alternate site | StorageGRID S3 Object Lock, compliance-mode retention on each object | Compliance |
| `azure-arizona` | US Gov Arizona | Version-level immutability, with unlocked per-version policies only Veeam's application can change | Governance |
| `confluence-shared-home` | US Gov Arizona | A locked container policy | Compliance |
| `jira-shared-home` | US Gov Arizona | A locked container policy | Compliance |
| `jira-database` | US Gov Arizona | A locked container policy | Compliance |
| `gitlab` | US Gov Arizona | A locked container policy | Compliance |
| `artifactory` | US Gov Arizona | A locked container policy | Compliance |
| `portal-database-ltr` | US Gov Virginia, with geo-redundant backup storage | Azure SQL Database's locked time-based immutability on each long-term retention copy | Compliance |

The Arizona copy of the Veeam jobs stays in governance mode because Veeam supports neither a default policy on its container nor locked per-version policies. The alternate site's object-locked bucket therefore holds every Veeam backup set's compliance-mode copy. Each quarter, and after any change to a repository, the backup operators try a privileged deletion and a shortened retention against a test restore point in each compliance-mode copy, and both must be refused. A spill caught in a locked copy is sanitized by destroying that backup set's key, under the KMP.

**Geographic protection.** Copies leave the data center on two paths. One goes to the alternate site over F19, landing on its hardened repository and in its object-locked bucket. The other goes over F20 to the immutable backup store in US Gov Arizona, which is encrypted with a key held in Arizona. No single site or region holds every copy. While the cloud hub is down, the data center keeps local copies, and the alternate site's standby runs on its last replication.

Separation means no shared failure, not distance alone. The [redundancy register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/redundancy.yaml) names each failure domain's site, platform, and administering credentials. A copy counts only when it sits in a domain apart from its primary. Every Veeam backup set therefore keeps one copy at the alternate site, outside the Azure tenant, and one in US Gov Arizona, away from both on-premises sites. The transfer window is how stale an off-site copy may grow, and a check fails any window longer than its system's recovery point.

| Placement | Primary | Off-site copies | Transfer window |
|---|---|---|---|
| Veeam backup sets | Data center | Alternate site hardened repository and object-locked bucket, and US Gov Arizona | As each restore point completes, so one job interval at most |
| Backup key manager | Data center | Alternate site KeyControl node | Continuous replication |
| Spoke Key Vaults | US Gov Virginia | Each spoke's recovery vault in US Gov Arizona | As each key is created or rotated |
| Documentation platform shared home | US Gov Virginia | Immutable backup store in US Gov Arizona | 15 minutes |
| Source repository and CI/CD pipeline | US Gov Virginia | Immutable backup store in US Gov Arizona | 15 minutes |
| Artifact and model registry | US Gov Virginia | Immutable backup store in US Gov Arizona | 15 minutes |
| Service desk platform | US Gov Virginia | Immutable backup store in US Gov Arizona | 15 minutes |
| Mission team applications and databases | US Gov Virginia | Geo-redundant backup storage in the paired region | Within an hour |
| Mission data lake | Data center | The ILM rule's copy on the alternate site's storage nodes | As each object is ingested, and within an hour of a missed placement |
| Training and experimentation | Data center | The ILM rule's copy on the alternate site's storage nodes | As for the data lake |
| Evidence store | US Gov Virginia | Geo-redundant storage in the paired region | Usually under 15 minutes |

One gap remains open. Gap `RG-001` covers the documentation platform and vulnerability monitor databases, whose point-in-time backups stay in US Gov Virginia. The Platform Team closes it by 2030-07-31 with a nightly verified dump of each database into a locked container in Arizona. Each dump keeps a monthly copy for a year, so it also meets the 4-hour policy's retention for both databases. KESTREL runs no air-gapped enclave, so no copy depends on rotating offline media.

**Who operates the backups.** The Veeam backup server holds every domain controller's image, so every Veeam role is Tier 0. Three vaulted accounts carry the roles, each bound to its own directory group. The Restore Operator and Backup Operator accounts, which restore systems and run jobs, sit in the KESTREL-BackupOps safe. The Backup Administrator account, the only one that can delete copies or shorten retention, sits in KESTREL-Backup with the repositories' root accounts, and every checkout needs an ISSO's approval. The local and domain administrator groups hold no Veeam role, and the console requires MFA.

**Destructive operations.** Deleting a backup or a repository, or changing a Veeam user, role, or MFA setting, also needs Veeam's four-eyes approval. The approver is the Security Administrator account, which the key custodians hold in its own safe, so no backup operator can approve their own request. An unapproved request expires after one day. Four-eyes does not cover shortening retention, disabling a job, or removing a lock. Those rest on the Backup Administrator safe's dual control, and the compliance-mode copies cannot be unlocked at all. Every Azure Backup vault must be associated with the backup store's Resource Guard, so disabling soft delete, reducing retention, or deleting data needs a Tier 0 administrator's grant for that one operation. Every request, approved, rejected, or expired, reaches the Security Team in Splunk with both identities. The register is [`infra/backup/security.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml), and Ansible applies it to the backup server.

**Encryption.** Every Veeam job is encrypted under its own key pair in the backup key manager, which is rooted in the HSMs. A copy job keeps each source job's key, so a system's copies at the alternate site and in Arizona form one backup set. Veeam encrypts all of its traffic, and copies reach the immutable store only over HTTPS. Copies taken before encryption was turned on stay locked until their period ends, under each store's own encryption, and the last of them expires no later than 2029-03-31. The KMP's Section 3 sets each key's rotation and escrow.

**Monitoring.** Every backup job reports its result to Splunk's `backup` index. Veeam's backup server forwards its job events, and the shared home jobs post a summary of each run. Each service that backs itself up writes one line per run, which its host's forwarder sends to the same index. A generated list of the jobs in [`infra/backup/jobs.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) gives each one's objective and owner. Three detections raise a finding when a job fails, when its last success is older than twice its policy's interval, or when a run takes more than twice its 14-day median. A job that stops reporting is treated as stale, not as quiet. Each finding goes to the Platform Team's backup operators, at high severity for a `4h` system, medium for `24h`, and low for `7d`. A finding still unworked after 30 minutes at high, 4 hours at medium, or a day at low escalates to the Platform Team lead.

**Integrity verification.** On the last Friday of each month, Veeam's full health check rereads every copy's blocks against their checksums, in every repository and object store. A copy that fails is a finding against the system its job protects, in the same queue and at the same severity as a failed job. The finding stays open until a new copy passes, rather than closing when the job is rerun. The shared home jobs store each file's MD5 with its copy instead. GitLab and Artifactory verify each base backup with `pg_verifybackup` before it is written, and the quarterly restore tests in Section 5 sample every kind.

**Posture dashboard.** One Splunk view shows, by recovery objective, each job's success rate and the age of its last good copy against the recovery point. It also shows failed health checks and every open coverage, strategy, and redundancy gap. It reports what the other records decide and changes none of them. Because it maps what the program cannot recover, only the Security Team, the CSSP's readers, and Splunk's administrators can open it.

**Compliance and coverage.** Each week a job compares what is protected with what should be, in two ways. First, it measures each protected resource's applied settings against its objective's policy: the policy applied, the schedule, the copies kept, and the lock period. Each divergence is reported under the objective it failed, naming who changed the setting and when, so the exception process can act on a local override. Retention shorter than the DMP's schedule for the same data is a records finding as well as a recovery one. Second, it reconciles the asset inventory in Jira Service Management Assets with the protected set, and opens a ticket to the owning team for each resource with no protection. Each such gap closes one of three ways: binding a policy, an approved exception under the risk acceptance process, or retiring the resource. A resource with no owning team goes to asset inventory and discovery, not to the backup queue. The open gaps are kept in [`infra/backup/coverage-gaps.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage-gaps.yaml), and fleet capture gaps go to Fleet Operations. Each month the Platform Team reviews every gap, so none is found only when its first restore is needed.


---

## 5. Restoration Testing and Manual/Degraded-Mode Fallback

*Traces to RC-3.2.1, RC-3.2.2, RC-3.3.1 to RC-3.3.3, RC-3.5.1, RC-3.5.2, and RC-3.5.3.*

**Restore testing.** Each quarter, the Platform Team restores a sample from every objective, using only the written procedure. The [restore testing strategy](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/restore-testing.yaml) names each quarter's sample, which rotates so a year reaches every system at the 4-hour objective, every service export, and, from Phase 3, the fleet's captures. Every test restores into a network with no route to production, and first restores or reaches the directory, the backup key manager, and the hubs' rule base. Someone other than the procedure's author performs each restore. Each step taken outside the procedure is raised as a defect against it rather than fixed in the moment. Each restore's elapsed time and data lost go into the objective validation register under Section 3, and a check fails a quarter's record that misses any of these rules.

- **Pass.** The restore finishes within its objective's recovery time, holds data within its recovery point, and passes Section 3's checks.
- **Yearly.** A full restore of the identity provider and of one mission team's prod spoke.
- **The registry.** Every model, signed release, and baseline is verified against its signature after the restore.
- **The fleet, from Phase 3.** Fleet Operations restores fleet captures to the spares or the simulator.

A failed test is a finding, and the restore procedure is fixed before the next quarter.

**Failover exercises.** *Traces to RC-3.3.1.* Once a year, KESTREL fails its mission-critical systems over and runs the mission from the alternate site, then fails back. The [exercise register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/exercises.yaml) holds the plan, and a check in the Validate infrastructure workflow holds this section to it. The exercise cannot run until US Gov Arizona holds the rebuild prerequisites, which POAM-2028-002 tracks. Its backups of the source repository and the registry, which a rebuild there restores from, were built and restore-tested by 2030-04-09 under SAR-2030-004. Its third milestone rebuilds one spoke there as a rehearsal, which does not count as this exercise. The first exercise ran from 2029-05-14 to 2029-05-17, and every system it measured returned inside its objective. POAM-2028-002 reopened on 2030-04-15 with each root's state copy due 2030-10-31, so the 2030 exercise moved from May to 2030-11-12 to 2030-11-15, with its cycle closing by 2030-11-30.

- **Scope.** Every system staged at the alternate site fails over to its standby. The source repository and its runners, one mission team's prod spoke, and Platform Prod's vault and registry are rebuilt in US Gov Arizona. The stations take part on the simulator, and the operating sites' admission control in discussion only.
- **How it runs.** The people who would staff a real activation run it from the alternate site's privileged access workstations, which surfaces badge, image, and license problems. The IRP's incident lead role, the CSSP, Microsoft, and the circuit carriers take part. The mission runs from the site for 8 hours, including one planned sortie on the simulator.
- **Success.** Each 4-hour system is in service within 4 hours with at most 15 minutes of data lost, and each 24-hour system in scope within 24 hours. Failback returns every system to the data center with nothing lost from the operating period. Each measurement goes to the objective validation register under Section 3.

**Tabletops.** *Traces to RC-3.3.2.* Every half year, the contingency roles walk this plan against a realistic disruption, without failing over any live system. The ISSM facilitates, since the ISSM holds no contingency role and so never decides as well. Each tabletop tests who may declare activation, the order of restoration, and the handoffs between roles. Every decision the group could not reach is recorded as a finding. Three tabletops are recorded in the exercise register, and the next two close by 2030-06-30 and 2030-12-31.

**Exercise findings.** *Traces to RC-3.3.3.* Every defect either exercise exposes is logged against what is responsible for it, with an owner and a due date before that exercise's next cycle. A defect in a CP section revises this plan, and one in a procedure or the printed roster revises that procedure. An architecture defect is carried by its POA&M item, and a missed objective by a gap in the objective validation register. A finding closes only with what changed, so none is carried forward as a known limitation. These findings stay apart from the IRP's improvement register, since they feed this plan and its owner.

**Manual fallbacks.**

| Process | How it keeps running | What it cannot do | Reconciling afterward |
|---|---|---|---|
| Flying the aircraft | Operators fly from the stations with local smart card sign-in | Load new plans or edge models from the cloud | None needed, since the stations keep their own records |
| Collecting data | Aircraft keep recordings on their storage modules, which hold about 72 hours | Fly past that limit without losing recordings | Recordings are ingested oldest first when the lake returns |
| Mission planning | Planners draft plans by hand at the stations, if the planning agent is unavailable | Draft with the agent | Each manual plan is entered into the planning queue afterward |
| Analysis | Analysts work from the last delivered products | Analyze new collection | New collection is analyzed in arrival order |
| Partner releases | Paused | Release anything | Releases resume in queue order |
| Retraining | Paused | Retrain any model | Resumes from the last snapshot |

**The manual procedures.** The people who perform each process wrote its procedure, which the [fallback register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/fallback.yaml) holds step by step. Each procedure names the inputs captured by hand, the approvals that stand in for automated ones, and the order in which the hand record rejoins the system. Every procedure is printed with this plan, so it can be read with every system down. A check in the Validate infrastructure workflow holds the table above and the one below to the register.

| Process | Can be sustained | Limited by | Captured by hand | Stands in for the automated approval |
|---|---|---|---|---|
| Flying the aircraft | without limit | The stations keep their own records and keys, so flying continues until a key period or a plan library ages out | Each sortie's launch and recovery times, the plan loaded, and any deviation | The shift lead approves each plan from the station's library |
| Collecting data | 72 hours | The storage modules fill after about 72 hours of collection | Each storage module's serial, aircraft, and hours | Nothing, since nothing leaves the aircraft |
| Mission planning | without limit | Planner staffing sets the number of sorties planned each day | Each manual plan, its planner, and the approval | The shift lead signs each manual plan |
| Analysis | 168 hours | Delivered products age out of mission use after about seven days | Each product an analyst relies on | Nothing, since no new product is released |
| Partner releases | 24 hours | After a day the program manager tells each partner of the delay, under Section 7 | Each release request received while paused | Nothing, since nothing is released |
| Retraining | 168 hours | Retraining becomes intolerable at seven days | The last snapshot each pending run would have read | Nothing, since nothing is trained |

**Triggers.** Fallback starts when one of these is observed. Each names the role that observes it and the signal it reads, so the decision does not rest on whoever noticed the outage first.

- Both circuits to the cloud hub are down for more than an hour
- The data center or the cloud hub answers no health probe from either other site for 30 minutes
- Sign-in to the directory fails from every site for longer than the 4-hour recovery time
- An incident at severity 1 or 2 under IRP Section 2 whose containment isolates a site, a hub, or the data center
- The mission-planning agent answers no request for 30 minutes, or its model is withdrawn

**Authority.** The program manager declares fallback and ends it, or the chief engineer if the program manager cannot be reached. Fleet Operations' operations lead may move the fleet to station-only operation at once to protect an aircraft in flight. The program manager confirms that decision within 4 hours.

**Ending a fallback.** A fallback ends only when four conditions hold. First, the systems the process depends on pass Section 3's checks after their restore. Second, the trigger has not been observed for an hour. Third, the reconciliation is assigned, with its owner and order. Fourth, for a fallback an incident started, the IRP's incident lead confirms containment holds. Resuming early can re-enter the fault, which is why the end needs as much care as the start.

**Training and drills.** Every person in a contingency role trains within 30 days of assignment, again whenever a procedure, a trigger, or a system under it changes, and each year. The roles include every one in Section 2, plus operators, planners, analysis leads, and release leads. Completions are recorded through the service desk's Training Completion request type. Each trigger is drilled once a year, from 2029-02, as a tabletop, on the simulator, or on the spare station, and never on a live station. Each drill's findings enter the improvement register, and the training content is reviewed after every drill and every real activation. Fleet drills with aircraft start in Phase 3.

---

## 6. Alternate Site and Telecommunications Arrangements

*Traces to RC-3.4.1, RC-3.4.2, and RC-4.1.1.*

**The alternate site.** A parent organization facility in a different region, over 250 miles from the data center, so no regional event reaches both. The [alternate site register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/alternate-site.yaml) holds the arrangements below, and a check in the Validate infrastructure workflow holds this section to it. The facility agreement names:

- The program manager and the chief engineer as the only people who may activate it
- Services at the 4-hour objective running there within 4 hours
- Work seats for the Platform Team, the Tier 0 administrators, and IT Operations within 24 hours
- KESTREL's priority access in an area-wide emergency, ahead of the parent organization's own non-essential tenants

**Separation.** Distance alone does not separate the sites, so the register judges each shared failure domain. The two sites draw power from different utilities, and neither depends on a cloud control plane. Three domains are shared, and each has an answer. The alternate site's circuit uses Carrier A and Meet-me point 2, so the data center keeps its other circuit when either fails. Both sites also share the directory forest and CyberArk, so the break-glass accounts and the HSM card sets are kept to work with the directory down.

**What is staged there.** Every service at the 4-hour objective that runs in the data center has a standby at the site, so operations begin there rather than being arranged there.

- Warm standbys for the directory and its DNS, an issuing certificate authority, the backup key manager, and CyberArk
- A second nShield HSM, with the escrowed keys
- The alternate site firewall pair, loaded from the rule base in the source repository
- A copy of every backup, in the hardened repository and the object-locked bucket
- Two privileged access workstations, and sealed break-glass credentials in the site's safe
- Printed copies of this plan, its call tree, and the manual procedures

Services at the 4-hour objective in the cloud recover into each spoke's recovery vault and recovery spoke in US Gov Arizona instead. A check fails if a 4-hour data center system has nothing staged.

**When it could still be unreachable.**

| Event | Answer |
|---|---|
| A DISN outage covering the region | The one-day services restore into the recovery spokes in US Gov Arizona, managed from the cloud |
| The parent organization's own emergency taking the facility first | The agreement's priority access, and the recovery spokes if the facility is closed |
| A travel restriction keeping staff away | Remote administration from the privileged access workstations at the operating sites, and the recovery spokes |

**Telecommunications.** The data center's two circuits come from different carriers. Each runs on its own path, through its own building entry, to a different meet-me point. No single carrier, path, or meet-me point can isolate it. Path diversity is verified against the carriers' circuit records rather than the order forms, and verified again after any carrier change, circuit move, or reroute notice. Every circuit is enrolled in advance in CISA's Telecommunications Service Priority program, through DISA, so carriers restore and provision it ahead of ordinary circuits. Every carrier agreement also carries the carrier's own contingency plan. Production traffic fails from one circuit to the other each quarter, from 2029-01, and runs there for a full business day. The alternate site has its own circuit to the cloud hub over DISN, which the yearly failover exercise proves.

**Not returning to the data center.** If the data center is destroyed, or cannot return within 30 days, KESTREL does not wait for it. The 24-hour services stay in the recovery spokes in US Gov Arizona, each mission team's zone in its own spoke. The alternate site becomes the on-premises primary. Activating the alternate site is an AO review trigger, and so is this decision.

---

## 7. Coordination with Related Plans and Information Sharing

*Traces to RC-4.1.1 and RC-4.1.5.*

**Who a real disruption brings in.** Each party below was consulted while this plan was written, on the subjects the table names (CP-2(1)). The record of each consultation sits with the plan in Confluence, and the [contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml) lists each party, which a check holds this table to.

| Party | Its plan or role | Consulted on |
|---|---|---|
| ISSM | The IRP, which runs alongside this plan whenever an adversary caused the disruption | The handoff from containment to restoration, and the known state after an incident |
| The parent organization | Its continuity of operations plan and occupant emergency plans for the data center and the alternate site | Where its plans and this one meet, and its emergencies that take the facilities first |
| The alternate site's facility manager | The facility agreement | Activation, staging, work seats, and priority access |
| Fleet Operations' operations lead | The fleet's operations authority, and the fleet and ground segment sections | Station-only operation, the fleet's manual fallbacks, and restoring the ground segment |
| The CSSP | Its service agreement | Monitoring during recovery, and its contacts during a disruption |
| Microsoft | Its authorization and service restoration | Restoring provider services, and the recovery spokes in US Gov Arizona |
| The circuit carriers | Their priority restoration and contingency plans | Circuit restoration, diverse paths, and the alternate site's circuit |

**Sharing during a disruption.** *Traces to RC-4.1.5.* Contingency information is CUI, and nothing classified is shared through any KESTREL channel. Program counsel and the PSO set the rules below, since disclosure is a classification and legal question before it is an operational one. A reportable incident follows the IRP's Section 3 instead, and these rules do not apply to it.

| Recipient | May be told | Released by | Through |
|---|---|---|---|
| A partner nation | That a release is delayed, and when it is expected | Program manager, or the chief engineer if the program manager cannot be reached | The foreign disclosure officer, first |
| The parent organization or another agency giving mutual aid | The services down, the sites affected, and the help asked for | Program manager | The recovery coordinator |
| Microsoft or a circuit carrier | Only the service or circuit identifiers its restoration needs | Recovery coordinator | The carrier's or provider's support channel |
| The CSSP | What it needs to monitor the recovery, under its service agreement | ISSM | The IRP's channels |
| The press or the public | Nothing, beyond what the program manager approves after public affairs review | Program manager | The program office's public affairs officer |

---

## Approval

**Reviewed By:** The ISSM, before the board's decision.

**Approved By:** The Configuration Control Board, chaired by the chief engineer, in [CCB-2027-134](Configuration-Control-Board-Decision-Log).

**Circulated To:** *Traces to RC-4.1.2.* The whole plan goes to the Platform Team, IT Operations, Fleet Operations and its operations lead, the Security Team, the ISSM, every team lead, and the CSSP. Outside parties receive the portions that name them. The parent organization receives Sections 6 and 7, and the alternate site's facility manager Sections 2 and 6. Microsoft receives the provider service identifiers in Section 7, and each circuit carrier its own circuits in Section 6. A printed copy is kept at the data center, the alternate site, and each operating site, so the plan can be read while systems are down. Each holder confirms receipt, and the [contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml) lists every holder.

**Approval Date:** 2028-09-11.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor, and after every exercise. The first annual review falls a year after approval.

**How a revision is made.** *Traces to RC-4.1.3.* The Platform Team lead reads each section against what KESTREL has built and the findings from restore tests, failovers, exercises, and objective validation. Fleet Operations' operations lead reads the fleet sections. Each revision goes to every holder under Approval, and the printed copies are replaced within 5 business days, so no stale copy stays in circulation. Lessons also go into Recovery Testing Strategy and the contingency training drills, not only into this plan's text.

**Revision Triggers:**
- A change to the organization, the systems the plan covers, or where they run
- A change to the business impact analysis
- The fleet's arrival in Phase 3
- A problem found while running or testing the plan
- A restore test, failover, or exercise showing an objective, a site, or a procedure no longer matches what KESTREL can do
- A change to someone on the roster
- A change to a governing requirement
- A product substitution recorded in the Security Implementation Plan, for any product this document names
