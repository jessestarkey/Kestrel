> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Configuration Management Plan.

# KESTREL Configuration Management Plan (CMP)

This plan sets how KESTREL's components are built, changed, hardened, protected, and retired, and how long its detection records are kept. It is the procedures half of the configuration management policy pairing. The policy half is the system security policy the program manager issues under Security Policy Framework (`GV-1.1`). It carries out the design decisions in the [Device and Infrastructure](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/03-device-and-infrastructure.md), [Network and Environment](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/04-network-and-environment.md), and [Detection](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/08-detection.md) sections of the SADD. It names the products that enforce them. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/03-device-and-infrastructure.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** CM-1 (partial) and CM-9 (full), held through DI-6.1.

> **Phasing.** This plan is approved in Phase 1 and governs every component from the day it is built. Some components arrive later. The data center's network sensors and the IT/OT DMZ arrive in Phase 2, and the fleet integrates in Phase 3. A rule marked "from Phase 2" or "from Phase 3" takes effect when its component arrives.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| CMP Version | 1.18.1 |
| Date | 2030-06-11 |
| Prepared By | Platform Team lead, with Fleet Operations for the OT and legacy sections and IT Operations for maintenance, reviewed by the Security Team |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 1.0 |
| Source SIP Version | 1.2 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-25 | Platform Team lead | Initial draft for Configuration Control Board review |
| 0.2 | 2026-11-30 | Platform Team lead | Added the datalink antenna and transmit power check to Section 9 |
| 0.3 | 2027-02-15 | Platform Team lead | Added the reference architecture, baselines as code, and fail-secure states to Section 4 |
| 0.4 | 2027-02-15 | Platform Team lead | Named STIG Manager as the system of record for STIG reviews, in Section 4 |
| 0.5 | 2027-07-14 | Platform Team lead | Added the rule base as code, rule base change governance, URL filtering, segment allocation, and out-of-band management to Section 8 |
| 0.6 | 2027-07-28 | Platform Team lead | Added the edge listeners, managed service integration, and internal connection review to Section 10 |
| 0.7 | 2027-08-11 | Platform Team lead | Added the asset inventory, subscriptions outside the landing zone, and license tracking to Section 1 |
| 0.8 | 2027-08-25 | Platform Team lead | Added the compute baselines to Section 4: dedicated hosts, server and container images, clusters, and management controllers |
| 0.9 | 2027-09-01 | Platform Team lead | Added the VDI golden image and its build to Section 4 |
| 0.10 | 2027-10-02 | Platform Team lead, with the Security Team | Added the security monitoring platform as code to Section 13 |
| 0.11 | 2027-10-07 | Platform Team lead, with the Security Team | Added resource logging to Section 13 |
| 0.12 | 2027-10-09 | Platform Team lead, with the Security Team | Added network logging to Section 13, and the out-of-band log path to Section 8 |
| 0.13 | 2027-11-02 | Platform Team lead | Added the organization and tagging framework to Section 1 |
| 0.14 | 2027-11-23 | Platform Team lead, with the Security Team | Added the Security Impact Analysis intake and its standing classes to Section 2 |
| 0.15 | 2027-12-19 | Platform Team lead, with the Security Team | Added the approved-flow baseline and micro-segmentation to Section 8, decision CCB-2027-063 |
| 0.16 | 2027-12-27 | Platform Team lead, with the Security Team | Added infrastructure and identity logging and identity log retention to Section 13, and the audit and accountability procedures as Section 15, decision CCB-2027-068 |
| 0.17 | 2027-12-28 | Platform Team lead, with the Security Team | Added audit record integrity, the separated logging administration, and full-disk behavior to Section 15, decision CCB-2027-069 |
| 0.18 | 2028-01-09 | Platform Team lead, with the Security Team | Added the landing zone pipeline, the Tier 0 workstation path, the secure defaults table, and detection of changes made outside code to Section 1. Replaced the claim that Azure Policy denies portal creation, which it cannot do, under decision CCB-2027-079 |
| 0.19 | 2028-01-10 | Platform Team lead, with the Security Team | Split the criticality tag into mission criticality and recovery objective, making eight required tags |
| 0.20 | 2028-01-14 | Platform Team lead, with the Security Team | Added the change record definition, the merge request change note, post-change validation, and privileged activation citations to Section 2 |
| 0.21 | 2028-01-25 | Platform Team lead, with the Security Team | Added the device compliance register, co-management of the compliance workload with Intune, and the quarantine OU that holds a failing workstation outside the Tier 0 silo |
| 0.22 | 2028-01-30 | Platform Team lead, with the Security Team | Added the browser and development tool extension allowlist to Section 7, from Phase 2, for SABER v2.0's DI-5.1.5 |
| 0.23 | 2028-03-01 | Platform Team lead, with the Security Team | Added anti-malware and tamper protection to Section 7, and made clear that Defender Antivirus blocks known malware from Phase 1 while EDR blocking waits for Phase 2 (DI-5.2.1 and DI-5.3.2). Pointed Section 2 to the agreed reauthorization triggers, and made the approved PPS baseline a generated, checked record in the appendix (GV-5.10.2 and NE-2.12.2) |
| 1.0 | 2028-03-27 | Platform Team lead, with Fleet Operations, IT Operations, and the Security Team | Approved by the Configuration Control Board in decision CCB-2027-099, after the Security Team's review. Added the roles and configuration item classes, the register of baselines under configuration control, and where the plan is stored, who receives it, and who may change it. Sent a STIG deviation that leaves residual risk to the Risk Acceptance Process (DI-6.1.1 and DI-6.1.2) |
| 1.1 | 2028-05-12 | Platform Team lead, with Fleet Operations, IT Operations, and the Security Team | Added end-of-support refresh to Section 3, storage and database baselines to Section 4, and the insecure protocol register to Section 6. Added per-application WAF policies to Section 10, trusted DNS and zone signing to Section 12, and the CSSP audit copy to Section 15. Rewrote maintenance in Section 14, and recorded eight new baselines |
| 1.2 | 2028-06-03 | Platform Team lead, with the Security Team | Set the log tiers, index sizing, the object-locked archive, and external forwarding in Section 13, and recorded the configured log lock and time synchronization to the GNSS time servers in Section 15 |
| 1.3 | 2028-06-30 | Platform Team lead, with the Security Team | Rewrote Section 10 for just-in-time access, remote access, idle connections, the designated access point, the boundary stack, the management path, and connection approval. Added network telemetry coverage and host and endpoint logging to Section 13 |
| 1.4 | 2028-07-18 | Platform Team lead, with the Security Team | The first annual review. Added the inventory dashboard and drift detection, the ground segment zones and conduits to Section 8, private endpoint, bot, API, and session monitoring to Section 10, and site DNS to Section 12. Denied untagged resources from Phase 2 |
| 1.5 | 2028-08-05 | Platform Team lead, with the Security Team | Added the tag value policy to Section 1, the service restriction policy to Section 6, and outbound TLS inspection to Section 8. Extended the approved PPS baseline with drift comparison and yearly recertification |
| 1.6 | 2028-08-24 | Platform Team lead, with the Security Team | Added decommissioning and orphan rules to Section 3, configuration monitoring to Section 4, and finding dispositions to Section 6. Added sensor placement and signature tuning to Section 11, and DNS threat defense to Section 12 |
| 1.7 | 2028-09-11 | Platform Team lead, with the Security Team | Added the retention of alert records to Section 13 |
| 1.8 | 2028-09-29 | Platform Team lead, with the Security Team | Added time drift monitoring and timestamp formats to Section 15 |
| 1.9 | 2028-10-18 | Platform Team lead, with the Security Team | Added the host firewall baseline to Section 6, host protection, custom indicators, unmanaged devices, and container and upload protection to Section 7, and the data service classes to Section 13 |
| 1.10 | 2028-11-06 | Platform Team lead, with the Security Team | Added device groups, isolation, device and file response, attack surface reduction, and device, application, and extension control to Section 7, and security groups, flow monitoring, segmentation drift, and segmentation testing to Section 8 |
| 1.11 | 2028-11-24 | Platform Team lead, with the Security Team | Added passive OT monitoring to Section 1, command inspection and datalinks to Section 8, denial-of-service protection to Section 10, and command inspection tuning to Section 11 |
| 1.12 | 2028-12-13 | Platform Team lead, with the Security Team | Added OT baselines and firmware to Section 4, rewrote network admission and wireless in Section 9, and added native detection tuning to Section 11 |
| 1.13 | 2028-12-31 | Platform Team lead, with the Security Team | Added correlation, enrichment, indicator tiers, and detection rules as code to Section 11, and the incident record rule |
| 1.14 | 2029-02-17 | Platform Team lead, with the Security Team | Added discovery reconciliation to Section 1, the quarantine sensor exemption to Section 8, and OT telemetry to Section 11 |
| 1.15 | 2029-04-05 | Platform Team lead, with the Security Team | Added detection gaps, the detection coverage view, behavior analytics, and OT anomaly content to Section 11 |
| 1.16 | 2029-05-22 | Platform Team lead, with the Security Team | Added the unpatchable asset register and fleet configuration drift to Section 4, and OT traffic profiles and GNSS spoofing and jamming detection to Section 11 |
| 1.17 | 2029-12-31 | Platform Team lead, with the Security Team | Added the AI and agent detection rules, AI-assisted rule drafting, detection validation and emulation, and threat hunting to Sections 7 and 11 |
| 1.18 | 2030-05-28 | Platform Team lead | Corrected the PostgreSQL support sentences in Section 3 to name version 17 and then 18, answering finding F05 of CRI-2030-014, under CCB-2027-203 |
| 1.18.1 | 2030-06-11 | Platform Team lead | Correction under CCB-2027-204. Version 1.17 holds three decisions. CCB-2027-189 of 2029-09-24 approved the AI and agent detection rules and rule drafting, CCB-2027-191 of 2029-12-28 validation and emulation, and CCB-2027-192 of 2029-12-31 threat hunting |

---

## Purpose and Scope

This CMP covers every component inside KESTREL's authorization boundary. That includes the IL5 cloud's hub and spokes, the data center, the alternate site, the IT/OT DMZ, and the fleet. It also covers the retention of KESTREL's detection records. It does not cover the performer's laptops or the parent organization's devices, though it sets the conditions they must meet to connect. Remediation deadlines for flaws belong to the Vulnerability and Patch Management Plan (VPMP).

Configuration Monitoring (DI-4.4 to DI-4.7) and Device Compliance (DI-4.1) check the running configuration against this plan. Their findings feed the compute, storage, and platform compliance dashboards in Splunk.

---

## Roles and Configuration Items

*Traces to DI-6.1.1.*

**Roles.** Configuration management on KESTREL has six roles. Each team keeps the components it runs on their baselines, and the Configuration Control Board decides what this plan routes to it.

| Role | Responsibilities | Decides |
|---|---|---|
| Configuration Control Board | Reviews this plan and each revision, the changes Section 2 routes to it, each new or changed baseline, and each STIG deviation | Approval of this plan and of those changes. A dispute it cannot settle goes to the steering committee |
| Platform Team | Writes this plan and keeps its baseline register. Owns the landing zone, the images, the cluster and host baselines, and the network configuration | Standard changes to its own baselines, through a reviewed merge request |
| Fleet Operations | Writes the OT and legacy parts of this plan, such as the fleet baselines in Section 4, and owns the fleet's baselines and firmware | Fleet changes, inside an OT maintenance window |
| IT Operations | Writes Section 14 and maintains the data center and alternate site hardware | Maintenance with the approved tools, inside the approved windows |
| Security Team | Reviews this plan and each revision against the SADD, reviews each change's security impact note, and owns the security monitoring platform's code | Whether a security impact note is complete |
| Owning teams | Keep each component they run on its baseline, and fix the drift Configuration Monitoring finds | Their own standard changes, under Section 2 |

**Configuration items.** Every component KESTREL configures is a configuration item, and each belongs to one class. The class sets how an item is identified and which copy of it is authoritative. An item comes under configuration control when Section 1 first provisions it, and leaves when Section 3 retires it.

<!-- ci-classes:start -->
| Class | What it holds | How an item is identified | Authoritative copy |
|---|---|---|---|
| Infrastructure and policy code | OpenTofu roots and modules, Azure Policy definitions, plan rules, admission rules, and the Splunk apps | Repository path and commit in GitLab | GitLab. A change made outside code is reconciled back into the code, under Section 1 |
| Golden images | Server, VDI, and container base images | Image name and version, or digest, recorded with the build that produced it | The image's build definition in GitLab, and the built image in Artifactory or the Azure Compute Gallery |
| Host configuration | Ansible roles that apply a STIG or a component's hardened settings, and the device compliance register | Role or register path and commit in GitLab | GitLab, applied by Ansible Automation Platform or Configuration Manager |
| Network configuration | The shared rule base, segment plan, approved flows, PPS baseline, and data center fabric policy | Repository path and commit in GitLab | GitLab, pushed through Panorama and the APIC |
| Hardware and software assets | Every server, workstation, network device, cloud resource, and installed product | Jira Service Management Assets object key, with the eight required tags | Jira Service Management Assets, fed by discovery under Section 1 |
| Application and model releases | Each application release's images and runtime settings, and each certified model | Signed release manifest, with every image by digest | Artifactory's release namespace, and the model registry from Phase 3 |
| Fleet devices and firmware | Ground control stations, launch and recovery equipment, aircraft, and their firmware | Assets object key and the approved firmware version for the device model | Jira Service Management Assets and the manufacturer's hardening guide |
| Governing plans and runbooks | This plan, the other governing plans, and the runbooks beneath them | Page name and version in its Document Control table | Confluence, with the wiki as its published copy |
<!-- ci-classes:end -->

**Baselines.** Each class's approved configurations are listed in the appendix, under Baselines Under Configuration Control, with the team that owns each and the workflow step that checks it. A new baseline, or a change to one, is a change under Section 2. A baseline whose component has not yet arrived is listed as pending, with the phase that brings it.

---

## 1. Provisioning and Secure Defaults

*Traces to DI-1.1.1 to DI-1.1.5, DI-1.2.1 to DI-1.2.3, DI-1.3.3, DI-2.1.1, and DI-2.1.2.*

**Cloud.** Every cloud resource is created by OpenTofu from code in GitLab, using the Platform Team's landing zone modules. The modules apply secure settings at creation. The pipeline's Conftest gate and Azure Policy block any resource that departs from them or lacks its required tags. The [deploy register](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/deploy.yaml) names how each OpenTofu root is applied, by one of two paths:

- **The landing zone pipeline.** After a root's merge request is approved, the [pipeline](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/landing-zone.gitlab-ci.yml) plans it on the protected main branch and runs the Conftest gate on the plan. A Platform Team lead who did not start the pipeline then approves the plan in the root's protected environment, and the pipeline applies that plan file. The jobs run only on the protected landing-zone runner, whose identity holds Contributor at the management group. It may grant only three data-plane roles, so it cannot widen anyone's access.
- **A privileged access workstation.** A root that grants privileged access or sets policy is applied by a Tier 0 administrator, with the same commands and the same gate, after the same reviewed merge. Today that covers the management group, the hub, the spokes, the evidence repository, and Entra ID.

A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/check_deploy.py) fails if a root is unlisted, if a pipeline root grants privileged access, or if the runner could grant a role outside its list.

**Changes made outside code.** Azure Policy cannot tell a portal change from a pipeline change, so it cannot deny portal creation. Instead, people hold write roles only through PIM, with a justification for each activation. A [Splunk detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cloud-change.yaml) flags every create, change, or delete a person makes. The owning team adds the change to code or reverses it within five business days. A Tier 0 workstation apply is closed by linking its merge request, and a break-glass change goes to an incident review.

**Secure defaults.** Each default is set by the landing zone modules and enforced twice, by the pipeline gate and by Azure Policy.

| Default | Pipeline gate | Azure Policy |
|---|---|---|
| No public IP address in any spoke, and public network access disabled | `secure_config.rego` | `kestrel-deny-public-ip` and each service's public network rule |
| Key Vault purge protection on, and key authentication off where a service offers it | `secure_config.rego` | `kestrel-keyvault-purge-protection` and `kestrel-ai-local-auth-disabled` |
| The eight required tags, each with a value the tagging framework allows | `secure_config.rego` | `kestrel-required-tags` and `kestrel-allowed-tag-values` |
| Encryption at the host, and customer-managed keys for disks, storage, and databases | `encryption.rego` | The encryption at rest initiative |
| TLS 1.2 or later, HTTPS-only storage, and key strengths at the KMP's floor | `crypto.rego` | The cryptographic baseline initiative |
| Resources only in the two US Gov IL5 regions | None | `kestrel-allowed-locations` |
| Every resource's logs sent to the security workspace | None | The resource logging initiative |

**On premises.** Every on-premises server is built from the same STIG-hardened Packer images and Ansible Automation Platform playbooks. That includes the alternate site and the IT/OT DMZ. Nobody builds a server by hand.

**Fleet.** Fleet Operations builds each station and launch system to its manufacturer's baseline under Section 4, from Phase 3.

**Approval.** Every provisioning change is a GitLab merge request. A second reviewer from the owning team approves it, checking it against the module's secure defaults and the required tags. The [protected branch settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/protected-branches.yaml) require a code owner, reset approvals on each push, and bar authors and committers from approving. Policy checks must pass before the merge button is available. A pipeline root then needs a second approval of its plan before it applies. The merged request and the approved deployment together are the provisioning record.

**Organization and tags.** The [tagging framework](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/tagging.yaml) sets how assets are grouped and what each required tag means.

- Every asset sits in KESTREL's one boundary, recorded by its placement under the KESTREL management group rather than by a tag. Each cloud spoke is one segment in one environment, in its own subscription, with resource groups named by function. Data center and alternate site segments follow the segment plan, and fleet equipment is grouped by operating site.
- The eight tags are the owning team, segment, environment, classification, mission criticality, recovery objective, exposure, and end of support. The framework lists each tag's allowed values, and end of support is the date the vendor stops security updates.
- Mission criticality is the worse of what the asset's loss and a wrong or compromised output would do, from the business impact analysis. It takes the four values the threat models use, and sets incident severity and remediation order. A mission-critical asset's loss halts signing, or its wrong output can affect a flight. A mission-essential asset's loss stops a mission function until restored, or its wrong output corrupts a mission product. Mission-support assets affect only the program's own work, and administrative assets affect no mission function.
- The recovery objective, `4h`, `24h`, or `7d`, comes from how long an outage of the processes the asset serves can last. It sets backups and recovery, and mission criticality never changes it.

A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_tagging.py) confirms every landing zone root's tags are within the framework, and each spoke's mission criticality and recovery objective match its segment's. Fleet equipment cannot carry tags, so its tags are attributes on its inventory record.

**Tagging enforcement.** Tags are enforced at three points, so ownership and classification do not decay as assets change. First, the pipeline's plan rules refuse any taggable resource missing a required tag or carrying a value the framework does not allow. Second, Azure Policy denies the same at the management group, which also stops a person removing or misspelling a tag on an existing resource. Third, the reconciler flags any discovered asset whose tag is missing or no longer allowed, such as an owner team that has been renamed, and opens a ticket to the owning team. That covers data center, alternate site, and fleet records, which carry their tags as inventory attributes. The tagging check fails if the plan rules or either policy drift from the framework, and Azure Policy has denied rather than audited since Phase 2 began.

**Asset inventory.** Jira Service Management Assets is KESTREL's one inventory, and every asset carries the eight required tags as attributes. The [inventory schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) names the object types and where each is discovered. Discovery feeds it from three sources:

- Azure Resource Graph, hourly, for every resource in KESTREL's subscriptions.
- Defender for Endpoint's device inventory, for every server and workstation, onboarded directly on premises under CCB-2027-075.
- The Cisco APIC, for the data center's network devices.

The ground segment is discovered passively instead, since an active probe could disturb a station during a flight. Nozomi Guardian sensors fingerprint each device from its own traffic, under Section 11. Their asset records feed the inventory's Ground segment device type, keyed by hardware address. Fleet Operations' maintenance records supply what the traffic does not carry, such as the launcher's firmware. Aircraft are a type of their own, keyed by tail number from Fleet Operations' records. Each hour an [OT reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/ot_reconcile.py) compares the sensors' observations with the OT device register. An observed device registered nowhere opens a Fleet Operations ticket and alerts the Security Team, since it is either unmanaged equipment or an impostor. A registered device unseen for 24 hours at a watched site is reported as removed or as a coverage gap. A firmware version the traffic carries that differs from the record is reported as drift for the next maintenance window.

The [reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/reconcile.py) compares each discovery run with the inventory. It adds new assets, updates changed ones, and marks as retired any asset discovery no longer finds. An asset missing a required tag opens a ticket to its owning team.

**Subscriptions outside the landing zone.** A [Resource Graph query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/unsanctioned-subscriptions.kql) finds any subscription in KESTREL's tenant outside the KESTREL management group. Each one opens a ticket, and the Platform Team either enrolls it under the landing zone or decommissions it.

**Inventory dashboard.** The [inventory dashboard](https://jessestarkey.github.io/Kestrel/asset-inventory/) shows how complete the inventory is after each hourly sync. Its figures come from the reconciler's own decisions, so the dashboard and the sync never disagree:

- Coverage, the share of discovered assets the inventory records, overall and by owning team.
- The share of discovered assets carrying every required tag.
- Drift awaiting the next sync: assets discovered but not recorded, recorded with a stale attribute, and recorded but no longer discovered.
- Each unmanaged asset with its owning team and missing tags, and each subscription outside the landing zone.

The Platform Team reviews it each working day, and the Security Team reads it before each ConMon report.

**Licenses.** The [license register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/licenses.yaml) records each contract's license metric, quantity, and how usage is measured against it. Open source products take their license from their SBOMs, and source-available products record their terms. The register is reviewed each quarter, and any usage outside its terms is licensed or removed. Peer-to-peer file sharing software is prohibited, enforced by application allow-listing on every host, the shared firewall rule base, and Defender for Endpoint.

---

## 2. Change Management

*Traces to DI-2.2.1 to DI-2.2.5, NE-1.1.3, and GV-5.11.1 to GV-5.11.4.*

**Standard changes.** A merged GitLab merge request is the change record for anything defined as code. Jira Service Management holds the record for everything else, including fleet changes. Each change records the components it touches, its security impact note, and its test result. The [change record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/change.yaml) sets those fields for both. A Change request in Jira Service Management is built from it, and every merge request opens with a [template](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge_request_templates/Default.md) asking the same questions. A [change note job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/change_note.py) refuses the merge until each question is answered and the test is recorded.

**Testing.** Cloud changes are tested in the owning team's stage cluster first. Tier 0 and data center changes go first to the alternate site's standby or a lab. Azure infrastructure is tested through its reviewed plan and the policy gate on it. A change with none of these records an exception and gets extra verification after it lands. A post-change compliance scan closes the record. For Azure, the apply job [asks Azure Policy for a fresh scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/post_change_scan.py) of every resource group the plan touched, and fails if any resource is non-compliant. A data center change reruns its Ansible playbook in check mode, which must report no drift. A Tier 0 administrator runs the same scan after a workstation apply.

**Impact analysis.** The security impact note answers four questions:

- Which components does the change touch, and what is their criticality?
- Does it change a boundary, a trust relationship, or an identity's access?
- Which controls does it affect, and does it weaken any of them?
- Could it reach an aircraft, a station, or a datalink?

The reviewer approves on that assessed risk, not on the change alone. Every change enters Security Impact Analysis (`GV-5.11`) through its note. A change the analysis finds significant goes to the SCA and the AO before it is built. Each analysis is recorded on its own SIA record, not in this plan. Once the change is built, the controls its record named are verified, starting from the Validate infrastructure checks the intake lists for each area, and the result goes in the record's Section 5.

**Security impact analysis intake.** An intake job runs on every merge request and classifies the change by the paths it touches, against a classification file kept with the pipeline templates. A change that touches no part of the authorization is a standard application release, and its merge request is the record. Any other change cannot merge until its description cites an SIA record from the Security Impact Analysis request type in Jira Service Management. The board also approved retraining within a model's approved envelope as a standing class, which the continuous training pipeline will classify once it is built. Service desk changes, including fleet maintenance, are raised in the same request type. Emergency changes are analyzed after the fact, within the board's two business day review.

**Reauthorization triggers.** Before proposing a change, its owner checks it against the triggers the ISSM agreed with the AO, listed on the [Ongoing Authorization](Ongoing-Authorization) page. The intake flags the ones a change's paths signal, and the ISSM judges the rest on each record. A change that meets a Reauthorization trigger does not take effect until the AO decides.

**Configuration Control Board.** The chief engineer chairs the board, which meets weekly. Its members are the PMO ISSE, the ISSM, the Platform Team lead, and Fleet Operations' operations lead. The lead of any team with a change on the agenda joins them. These changes go to it:

- Any change to the shared rule base on the hubs, the alternate site firewall, and the SDN controller
- Any change to the identity provider
- A new or changed interconnection
- A change to a system prompt's roles or limits
- A change to any governing plan the AO does not approve
- A change a reviewer contests, or one the impact note rates High

**Network changes.** Every firewall, SDN, or DNS rule change is a merge request with a second reviewer. The shared rule base goes to the board. Each ground segment firewall's rule set sits in Fleet Operations' repository, reviewed the same way and loaded in a maintenance window.

**Emergency changes.** An emergency change is one that cannot wait for the weekly board without leaving an incident uncontained or a mission service down. The incident lead or the Platform Team lead declares it. It runs through CyberArk, with the justification recorded on the change record when it is made. The board reviews it within two business days and confirms it, adjusts it, or reverses it. The emergency record names who declared it and the CyberArk or PIM session used. CyberArk does not reliably require a reason when a session connects, so the session's ID on the record is what ties the two together.

**Citing the record.** PIM asks for a ticket number on every activation. A change cites its CHG record, and incident work cites its INC record. A [Splunk detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/change-control.yaml) flags an activation citing neither, and the board reviews the change it served. Jira Service Management's records do not reach Splunk, so the detection checks the citation's form, not that the record exists.

---

## 3. Decommissioning and End-of-Life

*Traces to DI-2.3.1, DI-2.3.2, and DI-2.3.3.*

**Retiring a resource.** The owning team opens a Decommissioning request in Jira Service Management, under the [decommissioning procedure](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/decommissioning.yaml). The request names the asset, the data it held, and its component class. The owning team's lead approves it, with the ISSO as well for anything that held CUI or key material. What happens next depends on the component.

| Component | How it is retired |
|---|---|
| Cloud resource | Destroyed by the OpenTofu that created it, which revokes its workload identities and deletes its vault secrets and keys |
| Data center or alternate site server | Drives purged on site for reuse, or destroyed on site before the server leaves, under Media Protection Procedures Section 3, and its certificates revoked |
| HSM | Zeroized on site, and destroyed at its end of life |
| Aircraft or station, from Phase 3 | Keys zeroized, storage destroyed under Media Protection Procedures Section 3, and device certificates revoked |

A deleted vault key or secret stays recoverable for 90 days, and purge protection stops anyone purging it sooner. It is disabled at once, so nothing can use it while it waits.

**Closing the record.** Every retirement reclaims the asset's workload identities, service accounts, vaulted credentials, certificates, DNS records, firewall and fabric rules, backup jobs, and log sources. Before the request closes, the Platform Team runs the [residue check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/decommission.py) with the asset's names. It reads every register that records one of these, and every spoke's values, for any line that still names the asset. It also confirms the inventory marks the asset retired. The request holds the check's output and the certificate of sanitization or destruction, and closes only when the check finds nothing.

**Orphaned resources.** A resource is orphaned when its owning team or tag no longer resolves, or when the inventory has no record of it a week after discovery. It is also orphaned when idle for 60 days. Idle means no data access, sign-ins, traffic, or changes. Network plumbing such as virtual networks and route tables carries no activity of its own, so it is never judged idle. A [weekly job](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/orphans.py) on the key import host finds orphans from Azure Resource Graph, Assets, and the security workspace's activity, under the [orphan rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/orphans.yaml). It opens an Orphaned Resource request to the owning team, or to the Platform Team when no team resolves. The owning team then has 14 days to claim the resource, with a reason and a date of at most 180 days for its next review, or to retire it. An unclaimed one gets a Decommissioning request, and Splunk raises it to the owning team.

**End of support.** Each platform KESTREL runs itself, such as an operating system, a database engine, a hardware model, or an appliance line, has its vendor's end-of-support date in the [refresh register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/refresh.yaml). That is the date the inventory's end-of-support tag holds for each asset on the platform. Each platform also has a lead time, set from how long its refresh actually takes, 12 months unless the register says otherwise. A [forecast](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/refresh.py) runs in the Validate infrastructure workflow and on the clock's date. It fails in three cases:

1. A platform is inside its lead time with no refresh plan naming its replacement, dates, owner, and change record.
2. A refresh ends after the support it replaces, and nothing authorizes the gap.
3. A platform past its end of support has no authority to stay.

It also fails on any asset in the inventory export without an end-of-support date, since the forecast cannot see that asset.

**Staying past support.** A component authorized to stay in service after its support ends has its justification, offsetting controls, end date, and approving authority recorded in the register. The authority is a risk acceptance under the [Risk Acceptance Process](Risk-Acceptance-Process), whose ladder sets who decides, or a CCSD tailoring action the AO approved. The forecast reads the acceptance through `acceptances.py`, so the authorization lapses with it. The payload processing workstation is the known case under CCSD tailoring action 3, replaced by 2028-12-31, and it connects only if the AO re-dates that action. The forecast's first run found a second one: Ansible Automation Platform's database ran PostgreSQL 15 past its community end of life on 2027-11-11. IT Operations upgraded it to PostgreSQL 17 on 2029-03-13 under POAM-2028-007, which closed risk acceptance ACC-2028-004 on 2029-03-16. A further upgrade on 2029-10-23 moved it to PostgreSQL 18, ahead of PostgreSQL 17's final release, and the forecast tracks its next move.

---

## 4. Hardening Baselines and Frameworks

*Traces to DI-3.1.1, DI-3.1.2, DI-3.1.3, DI-3.1.4, DI-3.1.5, DI-3.2.1 to DI-3.2.5, DI-3.3.1 to DI-3.3.4, DI-3.5.1 to DI-3.5.3, DI-4.4.1 to DI-4.7.2, DI-4.9.1 to DI-4.9.3, and NE-1.2.1 to NE-1.2.3.*

**Reference architecture.** KESTREL's secure reference architecture is the system description's hub-and-spoke design, built in the cloud from DoD Mission Landing Zone and held to the DoW Zero Trust Reference Architecture. The SADD records how each outcome conforms to it. A change to the architecture is a change to the system description, approved through Section 2.

**Frameworks.** DISA STIGs and SRGs are KESTREL's hardening basis, with the Cloud Computing SRG's IL5 requirements in the cloud. Azure Policy initiatives carry them in the cloud, and Ansible roles carry them on premises. Each deviation from a STIG is recorded with its reason in the baseline's repository and approved through Section 2. A deviation that leaves residual risk is also accepted under the [Risk Acceptance Process](Risk-Acceptance-Process), and the deviation's record cites the acceptance.

**Fleet, from Phase 3.** Each manufacturer's hardening guide is the baseline for its ground control stations, launch and recovery equipment, aircraft, datalink terminals, and operating site services. A generic benchmark could disable a function a flight depends on, so the guide replaces it. Windows-based stations also take the DISA STIG unless the manufacturer documents a conflict, which is recorded as a deviation, plus application allow-listing and anti-malware. The [OT baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-baselines.yaml) (`infra/network/ot-baselines.yaml`) names each class's guide and revision. Fleet Operations proves each baseline on the spare stations and the simulator in Phase 2.

**Assets that cannot be hardened.** An asset that cannot reach a current baseline gets the compensating control baseline instead, which surrounds the device rather than configuring it. It has five controls, and all must be in place before the device connects:

1. It sits alone in its own OT zone.
2. Its only paths are the conduits the zone model names for that zone.
3. The site's Guardian sensor watches the zone from the day it connects.
4. The ground segment firewall applies Threat Prevention to those conduits as virtual patching.
5. Application allow-listing on the device permits only its approved software.

The [unpatchable asset register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/unpatchable.yaml) runs this baseline for each such asset, under VPMP Section 4. Its ground segment conduits take a virtual patching profile group, which resets every Threat Prevention match from low to critical, where the fleet's rule sets leave low matches to the vendor's default. Each flaw the asset carries is pinned to its threat IDs. Splunk raises every threat match, refused session, and sensor alert in the asset's zone every five minutes, where the fleet's detections raise only the serious ones every 15 minutes. The payload processing workstation is the one entry. Its replacement was accepted on 2028-12-19, and the AO closed CCSD tailoring action 3 without re-dating it (CCB-2027-168), so it stays disconnected. Fleet Operations validates the pattern on the spare station instead, in a bench maintenance window.

**Fleet firmware.** *Traces to DI-3.5.3.* Each OT device model has an approved firmware version and patch level, taken from the manufacturer's signed release list and recorded in the same register. Assets carries it as the approved firmware attribute on each model's object. OT patching moves a device to this version, and drift detection compares each device's reported version against it. A new version is proved on the spares bench and approved through Section 2 before any fielded device takes it.

**Fleet configuration drift.** *Traces to DI-4.7.1 and DI-4.7.2.* Fleet equipment is never scanned and never takes an agent. Its configuration is read in two read-only ways, which the [fleet drift register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-drift.yaml) sets for each class. Between windows, the Guardian sensors' asset records give each device's firmware, where the traffic carries it, and the protocols it speaks. In each maintenance window, Fleet Operations exports each station's, launcher's, and terminal's settings with the manufacturer's tool, and an aircraft's loaded model package is read when it connects. A comparison on the IT/OT DMZ's relays checks each capture against four baselines. These are the approved firmware above, the applications the zone model's conduits carry for the device's zone, the certified model packages, and the settings each hardening guide sets. It also raises a device that has gone unread for a day passively, or for eight days by export.

Each difference reaches the fleet operations watch as a Splunk finding, where the shift lead and the Security Team's on-call analyst decide it. Nothing changes fleet equipment automatically. A drifted device is restored only in a maintenance window through Section 2, or its baseline changes there.

**Network devices.** DISA STIGs harden the cloud hub's VM-Series firewalls, the data center hub's PA-Series pair, and the alternate site firewall. They also harden the ACI switches and APIC, and Infoblox NIOS. The STIG release for each device class, the management plane settings, and any deviation are held in `infra/network/device-baselines.yaml` and reviewed by hand in STIG Manager, since DISA publishes no SCAP benchmark for these products. Ground segment switches are hardened on the spares in Phase 2 and at each operating site from Phase 3. Management interfaces sit only on the out-of-band network and accept only CyberArk-brokered sessions. Administrators sign in over LDAPS against the domain controllers, Telnet, HTTP, and SNMP are off, and each device keeps only a console-only local account.

**IPv6.** Every KESTREL location runs IPv4 only, as `infra/network/device-baselines.yaml` records. IPv6 is enabled on a segment only when a service requires it, through Section 2, with filtering, logging, and first-hop protections that match IPv4. The alternate site follows the data center. The ground segment disables IPv6 and drops it at each site's conduit.

**Baselines as code.** The baselines live in the repository's [`infra/`](https://github.com/jessestarkey/Kestrel/tree/main/infra) folder, and the repository is the authoritative copy. An out-of-band change is reconciled back into the code, never the other way round.

- The landing zone's OpenTofu modules build each spoke peered only to the hub, routed through its firewall, and denying inbound traffic by default.
- Two Azure Policy initiatives are assigned at the KESTREL management group, so every spoke inherits them. The IL5 secure configuration initiative restricts regions, requires the inventory's tags, and denies public IP addresses, public data endpoints, key authentication on AI services, and vaults without purge protection. The cryptographic baseline initiative holds the KMP's TLS and key strength floor.
- Conftest checks each OpenTofu plan against the same rules before Azure Policy sees it.
- The RHEL 9 STIG is applied through OpenSCAP, with each approved deviation listed in the role's tailoring file.

Tags were audited in Phase 1 and are denied from Phase 2, so a resource missing a required tag cannot be created. Every change passes the Validate infrastructure workflow before it merges.

**Compute baselines.** Each class of compute starts from a baseline built in code, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/check.py) in the Validate infrastructure workflow holds them together.

- **Dedicated hosts.** Every cloud virtual machine and node pool runs on Azure Dedicated Hosts that its own subscription holds, as Microsoft's IL5 guidance requires in the US Gov regions. A VM size must belong to the family its hosts run.
- **Server images.** [Packer](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/servers.pkr.hcl) builds one golden image per approved server operating system, RHEL 9 and Windows Server 2022, on the data center's image build host. Each starts from the vendor's media, mirrored in Artifactory with its checksum, and takes the same STIG role as a running server. Every server at the data center, the alternate site, and the IT/OT DMZ is provisioned on the KVM hosts from the current image. Images are rebuilt for each month's patches and for each STIG release the board approves.
- **Container base images.** Every container image is layered on KESTREL's [minimal base](https://github.com/jessestarkey/Kestrel/tree/main/infra/images/containers), built on Iron Bank's UBI 9 minimal image. Each is pinned by digest and ends as a non-root user. The base is rebuilt each month and on any critical advisory, and a fix replaces the image rather than patching a running container.
- **Clusters.** Every AKS cluster is built from the one [baseline module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/aks). It has a private API server, access through Entra ID and Azure RBAC only, FIPS-enabled nodes, customer-managed keys for etcd and disks, and egress through the hub. Each workload namespace starts from the [namespace baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/baseline/namespace.yaml), which enforces the restricted Pod Security Standard and denies all traffic until an application's flows are added. Each week, kube-bench checks every cluster's nodes against the CIS AKS Benchmark. Its namespace is the only exception to the restricted standard.
- **Management controllers.** Each physical server's controller is configured through Redfish by the [`bmc_hardening`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/bmc_hardening) role. It keeps one KESTREL account whose password CyberArk holds, disables the vendor account, locks after three failures, and turns off every service but HTTPS. Its address is on its site's out-of-band network.
- **VDI golden image.** One Windows 11 Enterprise multi-session image serves every host pool, and each pool adds only its own tools. Packer cannot place a cloud build VM on a dedicated host, so a [build script](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/build-vdi-image.sh) makes a short-lived VM on the VDI spoke's dedicated hosts, with no public address. Run Command hardens it through the Azure control plane, so the VM accepts no inbound connection. It applies the same STIG GPOs from Artifactory over flow F41, after checking each checksum. The build account is then removed, and the VM is generalized and captured as a new [gallery version](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/vdi-images). The VM is deleted whatever the result.

**Storage and databases.** Every storage and database service and engine follows a baseline in [`infra/storage/baselines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml), which a check holds to the platform baselines, the service register, and the segment plan.

- **Cloud storage and databases.** Azure Policy denies public network access, anonymous blob access, and cross-tenant replication on storage accounts, and requires Entra-only authentication on Azure SQL. Each service takes connections only at a private endpoint in its own spoke. Access logs reach Splunk through the security export. Each PostgreSQL server also logs connections, disconnections, and checkpoints, and pgaudit records DDL and role changes, which Azure Policy reports where missing.
- **The data lake's object store.** DISA publishes no STIG for StorageGRID, so NetApp's hardening guidance sets the grid's baseline. Its endpoints take S3 over HTTPS only, under the KMP's TLS policy, with no legacy protocol. Its management interfaces sit on the out-of-band network, platform services are off, and audit messages go to Splunk. Each data lake zone has one bucket policy, [rendered from the baseline](https://github.com/jessestarkey/Kestrel/tree/main/infra/storage/bucket-policies). A mission zone admits its own team's workloads, the Data Team, the training zone's read of the released prefix under F18, the catalog's scan identity, and the backup service. It never admits the other payload vendor's team. After every change and each day, an Ansible job compares each deployed policy with its file and reports drift to Splunk.
- **Self-hosted databases.** Each engine KESTREL runs itself is hardened to its DISA STIG. Ansible Automation Platform's PostgreSQL takes the [`postgresql_hardening`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/postgresql_hardening) role under the Crunchy Data PostgreSQL STIG. Keyfactor Command's SQL Server 2022 takes the SQL Server 2022 Instance and Database STIGs. Each drops its default and sample accounts and databases, admits only its application's hosts, and records privileged actions in its own audit log. The ISSOs review each checklist in STIG Manager, since DISA publishes no SCAP benchmark for either.

Encryption of stored data is set under the KMP, not here.

**Platform services and applications.** Managed platform services follow the baselines in `infra/policy/azure/platform-baselines.yaml`, held by the Azure Policy initiatives and the plan rules. Each application follows its hosting baseline in `infra/inventory/hosting-baselines.yaml`: the runtime baseline for first-party code, and vendor guidance with a DISA STIG or SRG for each third-party product. A container or binary that departs from its hardening benchmark needs a waiver in `infra/policy/hardening/waivers.yaml`, approved by the board and expiring within a year. A waiver whose residual risk is above Very Low also needs a risk acceptance. Each managed service firewall admits only the sources `infra/network/service-firewalls.yaml` lists. These change only through Section 2.

**Recording STIG results.** STIG Manager is the system of record for every asset's STIG reviews. Results from the SCAP Compliance Checker and from the Ansible role's OpenSCAP scans are imported against the DISA STIG, keyed by DISA's vulnerability IDs. The ISSOs review the checks a scanner cannot decide and accept each asset's checklist, and STIG Manager exports checklists for eMASS. It runs in Platform Prod, with Azure Database for MySQL and sign-in through Entra ID.

**Configuration monitoring.** The live estate is compared with these baselines every hour, under the [configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml). The register has three monitors for baselines, besides the service monitor in Section 6:

- **Compute.** VDI desktops and clusters are read through Azure Policy and Defender for Cloud CSPM. Each data center and alternate site host's latest STIG scan is compared with the checklist the ISSOs last accepted in STIG Manager. A rule accepted as not a finding that is now open is drift. kube-bench's weekly node reports and Gatekeeper's audit of running workloads reach Splunk from each cluster's container logs.
- **Storage.** Every cloud storage account and database server is checked for public access, lost network isolation, and disabled access logging. Encryption stays under the KMP, and the data lake zones stay with the bucket policy job above.
- **Platform.** Every other managed service is checked in all four baseline areas. A foundation model deployment whose public endpoint is re-enabled, or whose ContentLogging capability no longer reads false, is a critical finding.

An area a baseline holds by a mechanism no policy reports, such as an OpenTofu module setting, names what catches a live change instead. The plan gate refuses it in code, and the cloud change detection or a Defender for Cloud recommendation reports it outside code.

**Rating and routing drift.** Each finding takes its owner, spoke, and environment from Assets, and the first of these rules that matches sets its severity:

1. A foundation model deployment reachable publicly or logging prompts is critical.
2. Any finding on a DMZ-facing or Tier 0 asset is high, and so is a production storage or database service open to public access or outside its network isolation.
3. Any other finding on a production asset is medium, and one on a dev/test asset is low.

Deadlines and queues follow the table in Section 6. Every finding also opens a Configuration Finding request in Jira Service Management to its owning team. The team fixes the asset, changes the baseline through Section 2, shows the finding is a false positive to the Security Team, or records a deviation under this section. The request records which. When a later run no longer sees the finding, it is marked resolved and its request is noted.

**Compliance dashboards.** Three Splunk dashboards, for compute, storage, and platform services, show conformance by owning team and spoke. They also list the open findings oldest first, with each deadline and whether it has passed, and what was resolved in the last 30 days. The Platform Team, the Security Team, the PMO ISSE, and the CSSP read them. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/check.py) holds the register to the baselines, the detections, and this plan.

**Fail-secure states.** Each component class that protects a boundary has a defined state it fails to, and keeps the information it needs to recover. Each behavior is tested in stage, or on the spares for the fleet, before KESTREL relies on it.

| Component class | On failure it | It keeps for recovery | Verified by |
|---|---|---|---|
| Hub and site firewalls | Drops traffic, and its high-availability peer takes over | The session table, synchronized to the peer | A failover test each year |
| Identity-aware access proxy and VDI brokers | Refuses new sessions | Its configuration, held as code | A stage test before each release |
| Policy decision points (data access, agent tools, admission) | Denies every request it cannot decide | Its decision log | A test with the decision point unreachable |
| Cross domain transfer gateway | Stops transfers and holds files in staging | The transfer log and staged files | A test with the solution's low side unreachable |
| Workloads that read secrets | Fails to start rather than fall back to a stored secret | Nothing beyond its deployment | A stage test with the vault unreachable |

Two fleet behaviors fail safe rather than secure, because failing closed would put an aircraft at risk. The ground segment firewall falls back to a fixed allow-list of approved commands if deep packet inspection faults, and a station never locks while its aircraft is airborne, under CCSD tailoring action 2. Both are recorded here as deliberate exceptions.

---

## 5. Device Compliance

*Traces to DI-4.1.1, DI-4.1.2, DI-4.1.3, DI-4.1.4, and DI-4.1.5.*

**Devices KESTREL does not own.** No device KESTREL does not own joins its network, and no AO exception allows one. Performer laptops reach KESTREL only through Pomerium and Azure Virtual Desktop, after a posture check. Parent organization devices use Pomerium alone (F38), and vendor devices use only the vendor host pool (F37). The interconnection agreement and the performer's CMMC Level 2 attestation record those terms. A performer laptop passes the posture check only when it meets all of these:

- It is managed by the performer, and its disk is encrypted.
- Its operating system is a supported version, patched within 30 days.
- Its endpoint protection is running and current.

**Privileged access workstations.** These are KESTREL's only owned endpoints outside the VDI pools. Configuration Manager in the Tier 0 enclave enrolls each one and checks it against this compliance policy:

- BitLocker on, with Secure Boot and a healthy TPM
- Virtualization-based security and Credential Guard on
- The operating system patched within the VPMP's deadline
- Defender for Endpoint running in blocking mode, with tamper protection on
- App Control for Business enforced
- No local administrator besides the Tier 0 break-glass account

[`infra/endpoint/device-compliance.yaml`](../blob/main/infra/endpoint/device-compliance.yaml) holds each check as code. Configuration Manager evaluates them as one baseline every four hours, and repairs Defender and the local Administrators group itself. Co-management moves only the compliance workload to Intune. Intune's policy requires the baseline's result, so Entra ID sees each workstation's state. The VDI session hosts get their own Intune policy, limited to the checks Intune can evaluate on multi-session hosts.

**Losing Tier 0 sign-in.** A workstation that fails any check loses Tier 0 sign-in at once, in two places:

- Entra ID blocks it, because the privileged Conditional Access filter requires a compliant device.
- An Ansible Automation Platform job, run every 15 minutes, moves it to the Quarantined Workstations OU, outside the Tier 0 silo, so it cannot get a Tier 0 Kerberos ticket. The job counts a workstation it cannot reach as failing.

The job moves the workstation back once it passes, and both moves alert the Platform Team in Splunk. A workstation still failing after 24 hours raises a second alert, and IT Operations reimages it. KESTREL has no mobile devices, and its workstations never travel.

---

## 6. Service Restriction and Least Functionality

*Traces to DI-4.2.1, DI-4.2.2, DI-4.3.1, DI-4.3.2, DI-5.3.3, and NE-1.3.1 to NE-1.3.3.*

**The policy.** Every KESTREL host and network path denies all services, ports, and protocols except those its asset type needs. The [service restriction policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-restriction.yaml) is the authoritative least-functionality standard. It names each asset type, the inbound services it may offer, and where it sits, and the PPSM record lists what crosses a boundary. A service sharing a port with a prohibited protocol, such as SMB 3 on port 445, names the protocol it replaces and the baseline that keeps the two apart. These are prohibited everywhere:

- Telnet, FTP, and TFTP
- SMBv1, and unsigned or unsealed LDAP
- SNMP v1 and v2c
- TLS below 1.2, and any cleartext management protocol
- HTTP for anything other than a redirect to HTTPS, or the retrieval of signed revocation data
- Syslog without TLS, rsh, and rlogin

The Security Team approves any protocol a manufacturer requires on fleet equipment, with compensating controls, confined to its conduit.

**The insecure protocol register.** The [register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml) names each prohibited protocol, the App-IDs the firewalls know it by, its secure replacement, and the methods that find it. It also classifies every application the shared rule base allows as encrypted, protected by the host, or permitted cleartext. A permitted cleartext application names the only rules that may carry it and the reason, such as DNS between resolvers that support no encrypted transport, or revocation data whose signatures protect it. A check in the Validate infrastructure workflow fails when a rule base change allows a prohibited protocol or an unclassified application. A protocol the firewalls cannot tell apart, such as unsigned LDAP or SMBv1, is found on the hosts that speak it, and its row names the baseline that owns it.

**Disabling a protocol.** Each protocol found is a finding in the register, with an owner and a due date set by the severity table below. The owning team moves the traffic to the secure replacement, turns the protocol off, and the same method that found it confirms it is gone. Only then is the finding marked disabled.

**Retaining one.** A legacy system that cannot leave an insecure protocol keeps it only as a registered exception, approved by the Configuration Control Board. The exception confines the protocol to one segment and its named peers, carries it in a tunnel where the endpoints allow one, raises monitoring on it, and cites its entry in the PPS baseline. Each exception names a review date, and the check fails once it passes. No exception exists today. The payload processing workstation would become the one exception only if the AO re-dates CCSD tailoring action 3.

**Scope and enforcement.** The policy covers every spoke, every data center and alternate site segment, the privileged access workstations, and the VDI desktops. Each asset type names its enforcement points, and every type has at least one built point on the host or the network. Windows Defender Firewall through Configuration Manager and firewalld through Ansible enforce it on each host. Each spoke's network security group, each managed service's own firewall, and each namespace's default-deny policy enforce it in the cloud. The shared Panorama rule base and the data center fabric enforce it between segments. Fleet equipment follows its manufacturer's service list from Phase 3, and the ground segment firewall permits only the zone model's conduits until then. The IL6 enclave is outside the policy, since it is a separate system.

**The host firewall baseline.** Every server and privileged access workstation denies inbound connections by default, through Windows Defender Firewall on every profile and the firewalld drop zone on RHEL. Each host then opens only the ports of its inventory groups, which the [host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) lists, and every one of those ports is a service its asset type above offers. The `set-host-firewall.yml` playbook applies the baseline when a host is provisioned and after each change to the register. A port is added only through a change under Section 2 that first adds the service to the asset type. The daily endpoint verification fails any host whose firewall is off or no longer denies by default.

A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_service_restriction.py) in the Validate infrastructure workflow holds the policy together. It fails when an asset type offers a prohibited protocol, when a spoke or segment sits under no asset type, or when an enforcement point's code does not exist. It also fails when a spoke's network security group admits a port that no asset type placed there offers.

**Finding a service out of policy.** Each hour, the configuration drift job compares ACAS's port enumeration of every host with the policy, under the [configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml). A host is held to the services of the asset type its Assets record names, or to every asset type placed in its segment when the record names none. Defender for Cloud CSPM reports the same for cloud machines. A Splunk detection also searches the hubs' traffic logs each hour for every prohibited App-ID, allowed or denied.

| Where it is found | Severity | What happens |
|---|---|---|
| A DMZ-facing or Tier 0 asset | High | Alerts the Security Team at once, and the owning team disables the service within 24 hours |
| Any other production asset | Medium | Opens a ticket to the owning team, fixed within 7 days |
| A dev/test asset | Low | Opens a ticket to the owning team, fixed within 30 days |

**Disposing of a finding.** Every finding, at any severity, opens a Configuration Finding request in Jira Service Management to the owning team, and a high one also reaches the on-call analyst. The owning team closes the request with one of four dispositions:

1. **Fixed.** The team disabled the service, and the next hourly run no longer sees it.
2. **Baseline change.** The service is needed, so the policy changes through Section 2 first, and the next run confirms it.
3. **False positive.** The scanner was wrong, and the Security Team records why on the request.
4. **Deviation.** The asset cannot drop the service, so the Configuration Control Board approves a registered exception, as for a retained protocol above.

A finding past its deadline shows as overdue on the compute compliance dashboard. The Security Team raises it with the owning team's lead at the weekly detection review.

---

## 7. Endpoint Security Controls

*Traces to DI-5.1.1 to DI-5.1.5, DI-5.2.1 to DI-5.2.6, DI-5.3.1, DI-5.3.2, DI-5.3.4, DI-5.4.2, DI-5.4.4 to DI-5.4.10, and DI-5.5.1 to DI-5.5.6.*

**Device control.** Across the IT estate, removable storage is blocked by policy, as the [execution and device control baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/execution-control.yaml) records. Windows hosts and the VDI image deny every removable storage class, and RHEL never loads the USB storage, Bluetooth, FireWire, or Thunderbolt modules. The one exception is the media intake station, which reads only encrypted government media and writes to none. Bluetooth is off on every Windows host. Cameras and microphones are off on every Windows host and in the VDI image, no app may reach either, and remote desktop sessions redirect neither. Permitted peripherals are keyboards, mice, displays, CAC readers, and the YubiKeys used for cloud break-glass. No other exception exists. A request for one is a change under Section 2, and the Security Team must approve it.

**Application control.** App Control for Business runs deny-by-default on the privileged access workstations, the VDI desktops, and Windows servers. Each host's policy starts from Microsoft's DefaultWindows example and adds publisher rules for its own signed software, with a hash where the publisher is not trusted. Fapolicyd does the same on Red Hat Enterprise Linux servers, including the IT/OT DMZ, trusting the RPM database and named paths for software installed another way. Policies audit in Phase 2 and enforce by Phase 3, one host class at a time through a change record. In audit mode, App Control logs event 3076 and fapolicyd an audit record for each program it would block, which the Security Team reviews before enforcement. To add a new program, a team opens a request in Jira Service Management, and the Security Team reviews it. The Platform Team then adds it to the execution_control role through a merge request.

**Attack surface reduction.** Beyond the four rules under EDR blocking, every Windows host runs ten more rules in block mode. Five stop Office from creating child processes, executable content, or code in other processes, including its communication application and Win32 calls from macros. The other five stop obfuscated scripts, scripts that launch downloads, executable email content, unsigned processes from USB, and Adobe Reader child processes. Two rules stay off, with their reasons in the baseline. One would stop Ansible and Configuration Manager, and the other duplicates the allowlist.

**Extensions.** From Phase 2, Edge on every Windows host and in the VDI image blocks every extension not on its allowlist, which starts empty. VS Code in the VDI image allows only the extensions the IDE plugin register approves, through its AllowedExtensions policy. A team requests an extension through the same request as a program. The Security Team reviews its publisher and the permissions it asks for, and reviews it again when either changes. Each approved extension is recorded under its browser's or tool's Assets record.

**Anti-malware.** Defender Antivirus runs in real time with behavior monitoring and cloud protection on every server, privileged access workstation, and VDI desktop from Phase 1. It blocks and quarantines known malware, and files the cloud protection service rates malicious, without waiting for an analyst. Potentially unwanted applications are blocked, and a user cannot allow or restore a detected file. Only files Microsoft rates safe are sent for analysis, and a daily and weekly scan check what real-time scanning missed. Windows takes its settings from the DISA Defender Antivirus STIG, and Red Hat Enterprise Linux from [`mdatp_managed.json`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/templates/mdatp_managed.json.j2). Hosts running payload vendor software run the engine in passive mode until the Security Team profiles that software. A daily Ansible job confirms each host's engine, behavior monitoring, tamper protection, and signatures, which must be under a day old.

**Tamper protection.** Tamper protection is on for every Windows host, so no local administrator or Group Policy can turn off Defender. The Tier 0 administrators own the tenant-wide setting, and each change needs the Security Team's approval through a change record. On Red Hat Enterprise Linux Microsoft offers tamper protection only in audit mode, so Splunk raises every tampering attempt on any host as a high-severity alert. The settings are recorded in [`coverage.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml).

**EDR blocking.** Defender for Endpoint's EDR ran in audit mode in Phase 1 and blocks from Phase 2. EDR in block mode is on in the tenant, and on Windows four attack surface reduction rules run in block mode. As a result, these are killed, quarantined, or blocked without waiting for an analyst:

- Malware that the antivirus engine missed, found from its behavior after the fact
- Ransomware behavior, such as mass encryption or deletion of shadow copies
- Credential theft, such as reading LSASS memory
- Abuse of vulnerable signed drivers, and persistence through WMI event subscriptions

Microsoft offers EDR in block mode on Windows only, so on RHEL the real-time engine with behavior monitoring does the blocking. The block-mode scope and its one exclusion are recorded in the [coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml). The exclusion is the hosts running payload vendor software, which stay passive until the Security Team profiles that software. No other host and no file path is excluded, and a new exclusion is a change under Section 2 that the Security Team approves. Fleet equipment runs no EDR sensor. The sensor runs on every server and privileged access workstation, each onboarded when it is provisioned, and the VDI session hosts onboard in their host pool build.

**Host protection.** Five protections layer above the engine, as the [host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) records for each operating system. First, controlled folder access blocks untrusted processes from changing protected folders on Windows, including the backup server's configuration backups and the vaults' safes. Second, network protection blocks connections to malicious addresses and domains on Windows, servers included. Third, web protection blocks malicious and phishing sites through SmartScreen in Edge and network protection elsewhere, and a web content filtering policy blocks five categories. Fourth, exploit protection turns on DEP, ASLR, control flow guard, and SEHOP system-wide on Windows, while the RHEL STIG's kernel settings do the same on RHEL. Fifth, virtualization-based security runs memory integrity on every Windows host and Credential Guard on every one but the domain controllers, and SELinux and kernel lockdown isolate RHEL's security functions. Where Microsoft offers less on Linux, the register names what covers the rest. The daily endpoint verification reads every setting back.

**Custom indicators.** The Security Team loads file hashes, certificates, addresses, domains, and URLs into Defender for Endpoint from the [indicator register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/indicators.yaml). Each indicator names its source, such as the CSSP or a hunt, its action, and an expiry no more than a year away. A check rejects a malformed value, an internal address, or an expired entry. Defender for Endpoint takes no YARA rules, so the CSSP's YARA rules run in the ClamAV engine that scans the pipeline and every upload.

**Unmanaged devices.** Device discovery runs in standard mode from the onboarded hosts, and excludes the management, IT/OT, storage, and ground segment networks, where it only listens. A daily job reconciles every device without a sensor against the inventory. An inventory host that should carry a sensor is a coverage gap for the Platform Team, and an unrecorded device is treated as rogue until it is recorded or removed.

**Containers and uploads.** The Defender for Containers sensor runs on every AKS node and detects malicious processes, container escapes, and malware in running containers. Every user upload is scanned with an engine the program already runs, as the [upload scanning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/upload-scanning.yaml) records for each application, together with the window before each scan finishes. An infected file is deleted, soft deleted, or quarantined, and the application's administrators and the Security Team are told.

**File integrity.** The 13 Tier 0 and CyberArk hosts watch their own critical files, since Defender for Cloud's file integrity monitoring needs Azure Arc, which KESTREL does not use. The RHEL HSM clients run AIDE with the nShield software in its rules and check daily. The Windows hosts audit every write, deletion, and permission change on the driver store, local policy, the directory database, the domain's policies, and CyberArk's folders. Splunk alerts on each change, and an analyst matches it to a change record under Section 2 before closing it.

**Boot integrity.** Every server must boot with Secure Boot and a TPM 2.0. The physical servers report both through Redfish, and the server images are built for Secure Boot firmware and a virtual TPM. The daily verification job confirms each running server booted that way, and the privileged access workstations report the same to Intune through their compliance policy.

**Automated investigation.** *Traces to DI-5.5.2.* Defender investigates every alert by itself and gathers its evidence, as part of its default protection since Microsoft retired the separate investigation experience in 2026. It may quarantine a file, remove a registry key or scheduled task, kill a process, stop a service, or disable a driver. Each device group's automation level decides whether that runs alone, under the [endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml). It remediates alone only on non-production hosts. On production hosts it recommends a remediation, and an EDR Responder approves or rejects it in the Action center.

The on-call analyst reads that queue each business day, since Microsoft drops a pending action after seven days. An investigation that reaches 10 or more devices from one entity waits for approval in every group. Tier 0 hosts and untagged hosts run no automated response, which also keeps automatic attack disruption away from them. On production, a policy application on the group's tag turns off attack disruption's device containment and isolation, so only non-production hosts are contained without a person. Attack disruption never disables a break-glass account, and nothing automated reaches fleet equipment.

**Device groups.** The [endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) places every host in a Defender device group by a tag the defender_endpoint role sets from the inventory. The Tier 0 group runs no automated response, and only the Tier 0 administrators act there, through a Defender custom role whose group signs in only from the privileged access workstations. The production group needs approval for every remediation, and the non-production group remediates on its own. The EDR Responders hold a Defender custom role scoped to those two groups, which leaves out every setting, tamper protection included. Defender XDR correlates the endpoint, identity, and Entra ID Protection alerts into one incident, while Splunk Enterprise Security correlates the cloud and network findings Defender XDR does not receive, and the incident record joins both.

**Isolation.** An isolated host can reach only the Defender service, so the Security Team can still investigate it. Isolation is full on both systems, since Microsoft offers selective isolation on Windows only. It is released when three conditions hold: (1) the incident lead confirms eradication on the incident record, (2) a full scan after eradication comes back clean, and (3) the owning team agrees. Microsoft releases an isolation after seven days, so Splunk raises it at six for the incident lead to renew or release. Automated isolation applies only to non-production hosts. The CSSP may isolate a production host only through a pre-approved playbook, which pages the Security Team, and a guard refuses Tier 0 and ungrouped hosts.

**Device remediation.** A responder kills a process, removes a file or registry key, or runs an approved script through live response, without touching the host. Only scripts in the live response library run, each held in the repository and signed, and unsigned script execution stays off. A remediation that changes a host's configuration also opens an emergency change record under Section 2.

**Live response.** *Traces to DI-5.5.6.* A responder opens an interactive live response session only through the privileged access path. That path is a PIM for Groups activation of the group holding a responder role, with a justification and the incident record as its ticket. Tier 0 hosts take a session only from a Tier 0 administrator on a privileged access workstation. Microsoft ends a session after 30 idle minutes and allows one session per device. The responder saves the session's command log to the incident record before closing it. The Action center history lists every command and remediation run in a session, which matters because Microsoft keeps portal sessions out of its machine actions API. A session a playbook opens through the API names its incident record in its comment, and the hourly response job raises one that does not. Each week an ISSO compares the Action center's live response entries with the incident records and raises any session no record holds.

**File response.** A confirmed malicious file is stopped and quarantined on every Windows host that saw it in the last 30 days, then blocked for good through the indicator register. Microsoft offers that action on Windows only, so on RHEL the file hash indicator blocks the file and live response removes copies already present. A false positive is restored only after the incident lead records it, and after the Security Team adds an allow indicator and tunes the detection. Windows restores through the library's restore script, while RHEL, where no user may restore a threat, reinstalls the file from its package or backup.

---

## 8. Network Architecture and Segmentation

*Traces to NE-1.1.1 to NE-1.1.4, NE-1.4.1 to NE-1.4.4, NE-1.5.1 to NE-1.5.6, NE-1.6.1, NE-2.4.1, NE-2.4.6 to NE-2.4.8, NE-2.8.1 to NE-2.8.3, NE-2.9.1, NE-2.11.1 to NE-2.11.3, and NE-2.12.3.*

**Rule base and drift.** One Panorama rule base, held as OpenTofu in GitLab, drives both hubs and the alternate site firewall over F35. The APIC takes the data center fabric's policy from the same repository. Every night the [`network-drift`](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/network-drift.gitlab-ci.yml) job plans the Panorama root and the ACI root against the live devices with the committed code. Any change the plan would make, or any resource changed outside OpenTofu since the last apply, fails the job, and its report names each drifted resource. Splunk raises the failure to the Platform Team and the Security Team, and raises a second finding when a day passes without a successful scan of both roots. The job runs on the release runner, which F35 admits to the management interfaces, with a Panorama administrator role that commits nothing and a read-only APIC user, so the scan cannot change what it reads. An unapproved difference is reverted within one business day through the change process, and an approved one is merged. Fleet Operations' ground segment firewalls keep their own rule sets and are outside this scan.

**The rule base as code.** The shared rule base is declared in [`rulebase.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), and the [Panorama root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/panorama) builds it in the `kestrel-hubs` device group. The baseline has the following properties:

- Every allow rule cites the data flows it carries, and every cited flow exists in the system description's flow table.
- Every allow rule names its applications, is never open at both ends, and carries the strict security profile group.
- Dev/test zones reach production only for F25's shared services, and nothing crosses between the two mission teams.
- Traffic leaves to the outside only for the outbound flows, and only to named URL categories, the DoD time servers, or the dynamic lists Microsoft and the CSSP publish.
- A management network is never a destination, and sends only its logs to the security monitoring segment, under F43.
- The last rule denies everything else, and every rule logs at session end.

A check in the Validate infrastructure workflow tests each property, and a test proves eleven broken rule bases are rejected.

**Changing the rule base.** A rule change is a merge request to the file with a second reviewer from the Platform Team. A change to the shared rule base also goes to the Configuration Control Board before it merges, under Section 2. The pipeline applies the merged file through Panorama over F35, and nothing is changed on a firewall directly.

**URL filtering.** Every allow rule's profile group blocks the malware, phishing, command-and-control, grayware, newly registered domain, dynamic DNS, and proxy avoidance categories. Allowed outside destinations are set by the rules themselves, never by category.

**Outbound TLS inspection.** Both hub pairs decrypt outbound TLS as a forward proxy and inspect it with the same profiles before re-encrypting it. Each pair re-signs the outside server's certificate with its own forward trust authority, an intermediate KESTREL's root signs at a key ceremony. The pair generates that key and never exports it, and every KESTREL host already trusts the root. The `kestrel-forward-proxy` decryption profile refuses any server KESTREL could not trust directly, meaning an expired, untrusted, or unknown certificate, a name mismatch, or a version or suite below the KMP's TLS baseline. Every allow rule that reaches outside over TLS is listed in the [rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) once, as decrypted or as exempt with its reason. Four are exempt today:

| Rule | Why it stays encrypted |
|---|---|
| `f29-m365-dod` | Microsoft asks that Microsoft 365 domains bypass TLS decryption and packet inspection |
| `f29-quarantine-sensor` | The same Microsoft 365 endpoints, reached only by a quarantined host's Defender sensor |
| `f11-cssp-telemetry-forwarding` | The CSSP's receiver authenticates each indexer by its forwarding certificate |
| `f12-f13-cds-provider` | The gateway and the cross domain solution authenticate each other, and the solution's guard inspects every transfer |

A first rule exempts mutual TLS between workload identities inside KESTREL, since decrypting it would break the identity it carries. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_decryption.py) in the Validate infrastructure workflow fails on an outbound TLS rule that is neither decrypted nor exempt, an exemption without an accepted reason, or a weaker profile. Adding an exemption is a rule base change under this section. Every decryption rule logs its handshakes to Splunk.

**Segment allocation.** The macro segments outside the cloud spokes are declared in [`segments.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml). The address ranges below are illustrative, from the notional plan.

| Site | Segments | Range |
|---|---|---|
| Cloud | The hub, and ten spokes, one subscription each | 10.20.0.0/16 |
| Mission data center | Infrastructure, Tier 0, each mission team's data lake zone, the ML training zone, shared reports, security monitoring, application hosts, backup, the IT/OT DMZ, and out-of-band management | 10.10.0.0/16 |
| Alternate site | Infrastructure, Tier 0, backup, and out-of-band management | 10.30.0.0/16 |
| Operating sites | Each site's five ground segment zones, one /20 for each site | 10.40.0.0/16 |

Tier 0, the DMZ, and the VDI spoke are each isolated behind their own managed interface. Each mission team's data lake zone is reachable only from that team's spokes and the ML training zone. A check tests the plan for overlaps, isolation, and reachability, and confirms the rule base's addresses and the hub's spoke entries agree with it.

**Micro-segmentation.** The rule base governs traffic between segments, and the approved-flow baseline in [`flows.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml) governs traffic inside them. Each team maps the flows its apps need, and anything not mapped is denied at three layers:

- **Spoke NSGs.** Each spoke's NSG admits only what Azure's platform needs, the mapped flows between the spoke's subnets, and the rule base's allow rules into the spoke. The NSG rules are generated from the baseline and the rule base, so an NSG never admits a flow the hub firewall refuses. The last rule denies the rest.
- **Cluster namespaces.** Each app runs in its own namespace, labeled with its team, environment, and payload vendor. The namespace starts from the default-deny baseline, and its policies allow only the app's mapped flows.
- **Data center fabric.** Each data center segment is its own ACI endpoint group in an enforced VRF, so two segments talk only where a contract joins them. Traffic leaving the fabric goes to the hub firewall through one external endpoint group, and the rule base decides it there. The [ACI root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/aci) builds the fabric policy from the segment plan and the baseline.

A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_flows.py) traces every NSG rule, app flow, and contract to the baseline or the rule base. It also rejects any flow that crosses the vendor split or takes a dev/test app to a prod destination. A change to an app's flows is a merge request to the baseline, reviewed as a rule base change is.

**Security groups.** Every rule names a group, never an address, so a rule keeps its meaning as workloads come and go. A spoke's subnet holds one tier, such as presentation, application, or data, and the spoke's tags give its environment, classification, and payload vendor. A namespace holds one app, and a data center segment is one endpoint group. The tiers are recorded in the baseline's grouping section, and the build resolves each group to its addresses only when it writes the rules. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_grouping.py) fails a new subnet with no tier, a namespace missing a label, or a rule or policy that names an address no group resolves to.

**Flow monitoring.** Traffic analytics records which network security group rule admitted or denied each flow in every spoke, and the hub firewalls log the rule each session matched. Splunk compares both with every approved allow rule. It raises traffic admitted by a rule the baseline does not hold, and flows denied more than 20 times in an hour between the same two subnets. Each week it also lists the allow rules that have carried no traffic for 90 days. The Platform Team asks the owning team whether each unused flow is still needed, and removes the rule through a change if it is not.

**Segmentation drift.** Every night, the `network-drift-segmentation` job reads each spoke's network security group and each production cluster's network policies, read-only. It [compares](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segmentation_drift.py) them with the rules the baseline generates. The job fails on a rule nobody approved, a rule admitting more than it was approved for, or a deny or default-deny policy that is gone. Splunk raises the failure as it does the firewall and fabric drift scan.

**Segmentation testing.** Twice a year the Platform Team, with the Security Team, places a probe in each source group and runs the [segmentation tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segmentation_probe.py) in `segments.yaml`. They try every path that must stay closed, covering the vendor split both ways and dev/test to each production mission and ML spoke. They also try data egress to an outside listener from every spoke and mission data segment. A path counts as refused only when the connection times out, since a host that refuses the connection proves the path is open. Each open path becomes a POA&M item, and its rule or topology defect is fixed through the change process. A check confirms that the rule base allows none of the paths, so an open path is always a defect.

**Out-of-band management.** Each site's management interfaces sit on their own network, cabled apart from the production data planes and reachable only from the privileged access platform's session hosts. Their logs leave one way only. Flow F43 carries syslog over TLS from these networks and the cloud hub's management subnet to the data center's Splunk forwarders, and the segment check rejects any other destination.

**Hub and spoke.** The cloud hub's VM-Series pair sits at the center of the ten spokes, and every spoke peers only with it. User-defined routes send all spoke traffic through the hub. Its rules deny traffic from any dev/test spoke to any prod spoke, apart from F25's shared services. They also deny traffic between the two mission teams' spokes. A PA-Series pair fronts the data center's ACI fabric.

**Zones and conduits.** Each operating site's ground segment has five zones, declared with their conduits in [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) under IEC 62443-3-2. Each zone takes the security level target its worst consequence sets. A zone where a compromise could cost an aircraft targets level 3, and a zone whose loss stops one site's services or corrupts recordings targets level 2.

| Zone | Security level target |
|---|---|
| Aircraft and datalinks | 3 |
| Ground control stations | 3 |
| Launch and recovery | 3 |
| Operating site services | 2 |
| Payload processing workstation, reserved and empty | 2 |

The IT/OT DMZ carries security level target 3. Each site has its own conduit, ending on its ground segment firewall. An encrypted tunnel over DISN carries it to the IT/OT DMZ (F33), and the firewall routes only the DMZ's range into it. No session spans IT and OT. The model has six conduits:

| Conduit | Between | Carries |
|---|---|---|
| C1 | Ground control stations and the datalinks | The command uplink and the telemetry downlink (F1, F2) |
| C2 | Ground control stations and launch and recovery | Launch and recovery sequencing, inside the site |
| C3 | Every zone and the site services | Name resolution, time, and network admission, inside the site |
| C4 | Ground control stations and the payload processing workstation | Recordings, built inactive unless the AO re-dates CCSD tailoring action 3 |
| C5 | Ground control stations, the site services, and the IT/OT DMZ | Recordings out and certified packages in over SFTP (F3, F6), logs, time, and revocation lists to the relays, and brokered maintenance from the jump hosts (F22) |
| C6 | The payload processing workstation and the IT/OT DMZ | Recordings, built inactive with C4 |

Each conduit targets the higher level of the zones it joins. The command, telemetry, and launch applications never ride C5, which is how F22 carries no command and control traffic.

**Conduit allow-lists.** The [ground segment root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/ground-segment) builds one rule for each conduit rule in the model, in the `kestrel-ground-segment` device group, and ends with a rule denying the rest. Every rule logs at session end, and the logs leave each site through the DMZ's relays. The DMZ's Panorama instance pushes the group, so firewall management never crosses from IT into OT. Fleet Operations validates the rules on the spare station and the simulator in Phase 2, and each site's firewall takes them when the fleet integrates in Phase 3. A change to a conduit follows the rule base's change process above.

**The IT/OT DMZ.** The DMZ holds four kinds of component and nothing else. Staging servers take recordings from the stations and write them to the payload's data lake zone, and hold counter-signed packages for the stations to collect. Relays carry the sites' logs, time, and revocation lists. Jump hosts end each maintenance session from the privileged access platform and open a second session to the station. The ground segment Panorama manages the site firewalls. The shared rule base reaches each component through one rule, and no rule names an address at an operating site.

**Monitoring and validation.** A Splunk detection compares every session at a conduit and at the DMZ with the model. It raises any that matched no conduit rule, was denied, or joined an OT zone to IT directly. A second detection raises the Guardian sensors' alerts for an unlearned link, node, function code, or protocol. A check holds the model to the segment plan, the rule base, the system description, and the detection on every change. A validation matrix built from the model gives the expected result for every zone pair, which Fleet Operations runs against each firewall in every maintenance window.

**Command inspection.** *Traces to NE-2.11.1 to NE-2.11.3.* The [command register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-commands.yaml) (`ot-commands.yaml`) lists every command in the launcher manufacturer's interface control document. The ground segment root builds one custom App-ID for the protocol and one for each command, matched on its opcode. Conduit C2 then allows each station role only its approved commands:

| Station role | Allowed at all times | Allowed in the maintenance window |
|---|---|---|
| Operational | Status reads, launch, and recovery | Parameter writes, firmware loads, and controller restarts |
| Spare | Status reads | Nothing |

Every other command, a maintenance command outside the window, and the two prohibited commands are refused by a deny rule that names them. Factory test mode and the safety interlock override are the prohibited pair. A command added by a firmware change starts under tuning, allowed and alerted, until the next tuning review under Section 11 decides it. Only C2 is inspected. The datalink crypto modules encrypt C1 before the firewall sees it, and C5 carries no control traffic.

**Inspection failure.** *Traces to NE-2.11.1.* Each inspection point's failure disposition was decided with the operations lead, who owns the launch and recovery process. C2 fails open to a fixed allow-list. If inspection faults or its queue overflows, the firewall labels the traffic unknown-tcp, and a fallback rule admits it only from operational stations to the launcher's port. A launcher that stops answering mid-recovery could cost an aircraft, so this is the safer failure. Every fallback session raises a finding, and the Guardian sensors keep watching the commands on that link. The conduit to the data center fails closed, since no control traffic is legitimate there. A rule refuses every control system application toward the IT/OT DMZ by name, so each attempt is raised.

**Datalinks.** *Traces to NE-2.8.1 to NE-2.8.3.* The [datalink register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/datalinks.yaml) records how each link is protected. Every frame is encrypted with AES-256-GCM under a traffic key only the aircraft and KESTREL's stations hold, so a valid tag proves its origin and integrity. The aircraft refuses any command frame whose counter is not above the last it accepted, so a captured command never runs twice. Keys follow KMP Section 3. Each station alarms on its operator console when a link health indicator crosses its threshold, such as lost carrier lock or a failed tag. Splunk raises the same records to the fleet operations watch. Fleet Operations runs the register's bench cases on the spares and the simulator before any aircraft carries mission data.

**Unidirectional gateways.** KESTREL uses none. The conduit carries recordings out (F3) and certified edge models in (F6), so a firewalled conduit with protocol inspection protects it instead.

---

## 9. Network Access Control

*Traces to NE-1.7.1 to NE-1.7.4, NE-1.8.1, NE-1.8.3, and NE-1.8.4.*

**Admission, from Phase 2.** Cisco ISE enforces 802.1X with EAP-TLS on every wired port in the data center and the alternate site, and on the spares bench. Each operating site follows from Phase 3. Devices present certificates from Active Directory Certificate Services, under the device 802.1X and aircraft and station profiles. EAP-TLS is the only method ISE accepts, so no password can admit a device. Every host-facing port runs closed mode with one device per port, as the [admission register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nac.yaml) records. Out-of-band management ports and links between network devices sit outside 802.1X, each with its reason there.

**Posture.** Privileged access workstations and servers must also pass a posture check, reassessed every four hours:

- A valid device certificate
- Defender for Endpoint running and reporting
- The operating system patched within the VPMP's deadline

A device that fails any requirement is quarantined at once, with no grace period. Each requirement takes its threshold from its source, so a change to the VPMP's deadlines changes admission without a change here. A change to the requirements themselves goes through Section 2.

**Devices without a supplicant.** Launch and recovery equipment, the ground data terminals, and the site services appliances cannot run a supplicant. They are admitted by registered hardware address, on their registered port, and only into their own zone. The OT device register is the list ISE admits, and an unregistered address, or a registered one on the wrong port, is quarantined. An address can be copied, so each of these zones already assumes an impersonator, and the Guardian sensors watch its traffic. Ground control stations and aircraft hold certificates and use EAP-TLS.

**Quarantine.** A device that fails authentication, fails posture, or presents an unregistered address takes the quarantine result. On premises, its port then reaches only the ISE policy service node and the patch and endpoint protection services. On the ground segment, it reaches only the site's policy service node, and a maintainer works on the device in person. Splunk raises each quarantine to the Security Team, and a ground segment quarantine also to the fleet operations watch. Each one is reconciled against the inventory under Unmanaged/Rogue Device Discovery. Each site runs its own ISE policy service node, so admission keeps working while the site is cut off.

**Wireless.** The command and payload datalinks are KESTREL's only authorized wireless, and the [wireless register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/wireless.yaml) lists every other kind as prohibited. KESTREL has no wireless LAN. Any future one must use WPA3-Enterprise with EAP-TLS. Embedded radios are disabled on every server, workstation, and station, apart from the station datalink radios, and the register names the baseline that disables each.

**Datalink antennas and power.** The datalinks must reach the aircraft, so they cannot be contained to a facility. Fleet Operations confirms each terminal's and aircraft's antenna and transmit power against the manufacturer's settings for the mission range, and records them in the wireless register. A survey of the facility perimeter follows any change to an antenna, a power setting, or the facility, and the spares bench is surveyed first. The link encryption protects whatever carries beyond controlled space.

**Rogue radios.** Bastille sensors look for rogue access points and unauthorized radios at the data center and the alternate site from Phase 2. They extend to each operating site from Phase 3. Since KESTREL authorizes no Wi-Fi or Bluetooth, any such emitter they locate is raised to the Security Team, who find and remove it.

---

## 10. Boundary and API Protection

*Traces to NE-2.1.3, NE-2.2.1 to NE-2.2.4, NE-2.5.1 to NE-2.5.4, NE-2.6.1 to NE-2.6.4, NE-2.6.6 to NE-2.6.8, NE-2.7.1, NE-2.7.2, NE-2.7.4 to NE-2.7.9, and NE-2.13.1 to NE-2.13.4.*

**API schemas.** API Management, injected into the DMZ's apim subnet in internal mode, sits behind the edge's WAF. The [API register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/api-protection.yaml) names each API and its published schema, and the edge root imports each schema as the API's operations. The protection policy follows these rules:

- A route the schema does not declare does not exist at the gateway, so it is refused. The register stands in for the runtime API inventory until `AP-5.7` builds it.
- Every parameter and body is validated against the schema in prevent mode. A field the schema does not list is refused, which stops mass assignment.
- The edge sets the client certificate's fingerprint and verification result in headers on every request, overwriting anything the client sent. The gateway policy admits only a verified certificate that a partner registration names.
- Each API's policy refuses a call whose nation in the path is not the caller's own, so one partner cannot read another's objects. The backend checks ownership again.
- Each partner system is limited to 60 calls a minute by its certificate, below the edge's limit for the whole API.

Every API's policy runs the gateway policy first, so no API can skip these steps. KESTREL's only API is new and built from its own schema, so it enforces from the start instead of in report mode. Partner nations onboard in Phase 3, so until then every call is refused. A check in the Validate infrastructure workflow ties the register to the schemas, the policies, the edge, and the external trust register, and Splunk raises unrouted calls, validation refusals, unregistered clients, and throttling.

**Edge listeners.** Application Gateway WAF v2 is a private deployment in the DMZ's edge subnet, with no public IP, and is built by the [`edge` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/edge). Its configuration follows four rules:

- Each user-facing application gets one HTTPS listener for its own host name, and plain HTTP is only ever redirected to it.
- TLS accepts version 1.2 and later, with only the CNSA suites, AES-256-GCM with SHA-384.
- Backends are reached over HTTPS, by internal names in their spoke's private zone.
- Each application has its own WAF policy, bound to its listeners, with its own request rate limit.

The root's tests check each rule, and reject a non-CNSA suite or a public backend.

**WAF policies.** The [WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml) sets every policy, and the edge root builds one per application from it. Each policy follows four rules:

- It runs Microsoft's Default Rule Set 2.1, which scores anomalies and blocks a request scoring 5 or more.
- It inspects every request body, and refuses a body over 128 KB or an upload over 100 MB, so nothing passes partly uninspected.
- Its custom rules refuse any method the application's clients do not use, and any administration path from outside. Administrators work from the VDI pools and the privileged access workstations instead.
- It blocks in Prevention mode. A new application's policy may start in Detection mode for tuning, for at most 30 days, and then moves to Prevention with the Security Team's approval. The register records the day it started.

A gateway-level policy in Prevention mode covers any listener added without its own. A check in the Validate infrastructure workflow ties the register to the edge's applications and the demo clock, and fails on a policy left in Detection past its 30 days without a board extension. Microsoft recommends Default Rule Set 2.2, which the Platform Team adopts after a tuning pass once the provider and Azure Government both offer it.

**Bots and request limits.** Every policy also runs Microsoft's Bot Manager rule set 1.1, which blocks known bad bots, allows verified good bots, and logs unknown ones. No KESTREL automation is exempted, since the partner systems are the only machine clients outside the boundary, and API Management limits each one by its certificate. Each application carries two per-client limits counted over one minute. The whole-application limit is set with the application in the edge root. A far lower limit of 20 requests covers the paths where the application takes a credential or a sign-in response, so password spraying is throttled first. Splunk raises a client that trips the sign-in limit, and a client the bot rule set blocks 50 times in an hour.

**Denial-of-service protection.** *Traces to NE-2.5.1 to NE-2.5.4.* The [denial-of-service register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ddos.yaml) (`infra/network/ddos.yaml`) sets each layer's protection, and each root builds its layer from it.

- DISA's internet access points and the Boundary Cloud Access Point absorb volumetric and protocol floods upstream, which KESTREL inherits under the connection approval. KESTREL holds no public IP address in Azure, so an Azure DDoS Network Protection plan would protect nothing and is not deployed. If the government AO ever approves a public address, the plan comes with it.
- Each application's WAF policy carries a ceiling counted across every client, at least five times its per-client limit. A request flood spread across many addresses is then still refused, and Application Gateway scales out to ten instances before that.
- Every zone on the hubs has a zone protection profile with flood thresholds for SYN, UDP, ICMP, and other IP traffic, which alarm, then throttle, then drop. The profile on a spoke or site zone also bounds what that zone can send, so no workload can flood the hub, another spoke, or ML Prod's endpoints. Every profile discards spoofed source addresses.
- Every access port in the data center's fabric has storm control, which shuts down a port that floods broadcast, multicast, or unknown unicast traffic.

Splunk detections raise floods in both directions, spoofed addresses, the edge's ceilings, and storm control shutdowns, and the network posture dashboard charts the flood events. The thresholds are tuned against each zone's observed peak in its first month, and each change is a change record. A check in the Validate infrastructure workflow fails when a public IP appears without a plan, or a zone, application, or detection is missing from its layer.

**Managed service integration.** Each managed service is injected into a dedicated subnet, delegated a subnet, or reached only through a private endpoint, as [`service-integration.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-integration.yaml) records. Each entry states the service's interface and every connection it makes out of its spoke, with the ports and the data flows each carries. A check confirms every such connection is allowed by the shared rule base for those flows, so a service cannot depend on a path the firewalls would refuse.

**Private endpoint monitoring.** The [endpoint register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/private-endpoints.yaml) lists every service reached through a private endpoint, and Splunk watches each one in three ways:

- A daily job on the key import host resolves each service's name through KESTREL's resolvers. A public address, an address outside the spoke's endpoint subnet, or no answer raises a high finding. The Key Vaults are resolved by the vault network job instead.
- Each attempt Azure Policy denies to turn public access back on, and each deleted endpoint or endpoint connection, raises a high finding. Any policy exemption already raises its own.
- Flows to an endpoint subnet that the hub denies raise a medium finding, naming the client and the endpoint.

A stale job raises its own finding after 26 hours. A check in the Validate infrastructure workflow ties the register to the service register, the private DNS zones, the IL5 initiative, and the detections.

**Internal connection review.** Each service's owner reviews its connections every quarter and ends any that no longer match a documented flow. The register records the date of each review, and each ended connection with its date and reason. The check fails once a service goes a quarter without review.

**Just-in-time port access.** No NSG rule admits a cloud management port standing. A Tier 1 administrator asks for a window through a JIT Port Access request on the service desk, and a Platform Team lead approves it. A request qualifies only when it names an approved change or an open incident. The [`jit-port-access.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/jit-port-access.yml) playbook then opens one port to one source address in the platform pool. The window closes automatically after 3 hours at most, and an hourly run closes any window past its end. Defender for Servers' own just-in-time access is not used, since CCB-2027-075 holds Defender for Cloud. On-premises management ports accept only CyberArk's session hosts, so they need no window.

**Remote access.** KESTREL offers no network tunnel to any remote user. Performers, program office staff, vendors, and CSSP analysts reach it through Pomerium or Azure Virtual Desktop. Neither path routes the user's device onto KESTREL's network. No split tunnel can exist, so KESTREL grants no split-tunnel exception. The [remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) names every path, and a check fails on any rule from the outside that allows a remote access or tunneling application.

KESTREL authorizes two types of remote access, each with its own restrictions:

- **Browser access through the identity-aware proxy.** Pomerium admits one web application at a time: GitLab and CI results for performer developers, and approvals and backlogs for program office staff. It is the clientless path, so it serves only tools a browser can use, and it opens no network path to any spoke.
- **Virtual desktops.** Every other remote task runs in a VDI host pool, one per team or party, each in its own subnet with only its own firewall rules. The desktops pass the display, keyboard, mouse, and the sign-in smart card or security key, and nothing else. Drive, clipboard, printer, USB, serial, camera, and microphone redirection are off. The host pools and their workspace refuse public network access, so the brokers are reached only through their private endpoints in the DMZ.

A new use outside these two types needs a CCB decision before any connection is allowed.

**Watching remote sessions.** Every host pool and the VDI workspace send their connection, error, checkpoint, management, host registration, network, and feed diagnostics to the security workspace, which exports them to Splunk. Splunk raises four patterns:

- An account failing to connect five times in 15 minutes.
- An account holding desktop sessions from two client addresses within an hour.
- A session host registering under a name the VDI root never gives, which points to a stolen registration token.
- No desktop checkpoint for 26 hours, which means nothing is watching.

Ending a session during an incident follows IRP Section 5.

**Idle connections.** Each server or gateway ends a remote session's connection itself, rather than waiting for the client. VDI sessions end after 15 idle minutes, and Windows servers end idle and disconnected RDP sessions after 15 minutes. RHEL 9 servers end SSH connections idle for 10 minutes under the STIG, and network devices end management sessions after 10 minutes.

**Designated access point.** Every flow to or from outside KESTREL's own sites crosses a managed interface. In the cloud that is the Boundary Cloud Access Point and the cloud hub, and the data center's own egress crosses the data center hub. The [access point register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/access-point.yaml) records the interfaces, the stack at each, and the connection approval. Four rules keep every path on them:

- No subnet has default outbound access, and every spoke subnet routes everything through the hub firewalls, with learned routes ignored.
- Azure Policy denies public IP addresses, NAT gateways, and any route straight to the internet, so no resource can open a path around the access point.
- Every flow the system description marks as crossing the boundary names its managed interface.
- No OpenTofu root builds a resource that would give anything a public path.

A check in the Validate infrastructure workflow tests all four. A Splunk detection raises any attempt Azure Policy denies, so a bypass attempt is investigated even though it failed.

**Mission-owner boundary stack.** Behind the access point, inbound traffic meets the hub's VM-Series pair, with Threat Prevention blocking, then the DMZ's edge with its WAF policy. Outbound traffic meets the same firewalls, which allow only named URL categories and dynamic lists and block known-bad categories. The firewalls' logs reach Splunk under F43, and Splunk forwards every index to the CSSP.

**Management path.** KESTREL is administered only from the privileged access workstations and the platform VDI pool, through CyberArk's session hosts. Management interfaces accept connections only from those session hosts, and no rule opens a connection into a management network. Administrative sign-in from any other device is blocked by Conditional Access.

**Connection approval.** The Security Team keeps KESTREL's registration with DISA current. Any change to an internet-reachable address, a service or port at the boundary, KESTREL's impact level, or its interconnections updates the registration and the PPSM entries together, as the change's Security Impact Analysis flags. No new external exposure accepts traffic until DISA approves it. The Security Team reviews the registration each year with the interconnection agreements.

---

## 11. Traffic Inspection Tuning

*Traces to NE-2.11.1, NE-2.11.4, NE-3.2.2, NE-3.2.4, NE-3.2.5, NE-3.8.1 to NE-3.8.4, and NE-3.9.1 to NE-3.9.3.*

The template flags NE-2.11.4, NE-3.2.5, and NE-3.8.2 as reading like logs of tuning events. KESTREL states the standing rule for each here. Each tuning change is a merge request, so the GitLab history is the log.

**Command inspection on the conduit.** Each ground segment firewall parses the launch and recovery protocol between the stations and the launcher, under Section 8 and the [command register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-commands.yaml). Fleet Operations builds and tests the rules on the spares bench in Phase 2, and each site takes them when the fleet integrates. A DPI fault falls back to a fixed allow-list of operational stations and the launcher's port, so launch and recovery are never cut off. The fault alerts Fleet Operations and the Security Team. The conduit to the data center fails closed, and any control traffic seen there is refused and raised.

**Tuning command rules.** *Traces to NE-2.11.4.* Fleet Operations and the Security Team review the command rules each quarter, and after each maintenance window that changes launch equipment. They read every refused, tuned, and fallback session since the last review, and file the review under `infra/network/dpi-tuning/`. A review may settle a command under tuning, narrow a role's allowed set, or fix a pattern that misidentified a command. It may never add a command to a role's allowed classes, which takes a change under Section 2. A new command runs in detection mode, allowed and alerted, until a review decides it, so a false positive never halts a launch. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_commands.py) fails when a command under tuning outlives its review quarter or a quarterly review is overdue.

**Intrusion prevention modes.** Threat Prevention blocks at the DMZ's inbound paths, the circuits, and each operating site's conduit. East-west rule sets between spokes start in alert mode. A rule set moves to blocking after 30 days without an unexplained false positive, with the Security Team's approval. No rule set is currently kept in alert mode past its 30 days.

**Signature tuning.** *Traces to NE-3.2.5.* A signature that fires on known-good behavior is narrowed to exempt the specific hosts involved, through a threat exception on that one signature in one rule set. It is never disabled outright, and never exempted for every address, so the threat class stays covered everywhere else. Each narrowing is an entry in the [intrusion prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml), under `tuning`, and the Panorama root writes it into the profile. The entry names the signature, the rule base address objects it exempts, the alerts that showed the behavior is known-good, its approver, and the date it is next reviewed. A check in the Validate infrastructure workflow fails when a narrowing exempts every address or a whole spoke, or when its review date has passed. The Security Team reviews every narrowing each quarter, removes any whose cause has gone, and files the review under `infra/network/tuning-reviews/`. The check also fails when that quarterly review is overdue. Sensor notices are tuned in Corelight's own policy under the same rule. Tuning never promotes a path to blocking, which stays under the promotion rule above.

**On-premises sensors.** *Traces to NE-3.2.2.* Corelight sensors add detection where the hub firewalls do not see. The [sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/sensors.yaml) places one on a tap of the data center hub pair's fabric-facing links, and one on an ACI SPAN session of the mission endpoint groups, which the fabric joins without the hub. A third sits on a tap of the IT/OT DMZ, and a fourth on a SPAN session inside the alternate site's firewall pair. No sensor sits inline, since an inline failure on those links would cut mission traffic, and an inline sensor would have to fail open. Every data center and alternate site segment is watched by a sensor, except the out-of-band networks, whose management sessions the privileged access platform records. A check in the Validate infrastructure workflow fails when a segment is unwatched without a reason, a sensor sits inline and fails closed, or the sensors exceed their license. The SPAN sessions are set at build under a change record, like the fabric's other access policies.

**Passive monitoring.** *Traces to DI-1.2.1, DI-1.2.2, and DI-1.2.4.* Nozomi Guardian sensors learn each ground segment zone's normal traffic, then alert on deviations. They never act on traffic. The [sensor register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-sensors.yaml) places one at each operating site on a SPAN session of every zone, plus one on the spares bench in Phase 2. Each listens on capture ports with no address, and Smart Polling, Guardian's active querying, is never licensed or enabled. Decoders built from the manufacturer's interface documents let the sensors parse the datalink frame headers, which stay in the clear, and the launch and recovery protocol. From these they read each device's identity, and its firmware where the traffic carries it. Each maintenance window that changes equipment ends with a re-profiling, which Fleet Operations and the Security Team approve. A re-profiling may not absorb a deviation the Security Team has not explained. A Splunk detection raises any configured ground segment zone whose sensor has sent nothing for an hour, so a silent sensor is not read as a quiet zone. It leaves out the reserved payload workstation zone, which no sensor watches yet.

**Passive baseline profiling.** *Traces to NE-3.8.1 to NE-3.8.4.* Each site's normal traffic is profiled in two layers, under the [profile register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-profiles.yaml). First, each Guardian sensor learns the site's nodes, links, protocols, and function codes, and the process values its decoders read. Second, a weekly Splunk report profiles each conduit conversation's hourly sessions and bytes over 28 days from the ground segment firewall's logs. That gives the message rates and periodicity the sensors' learned objects do not record.

- **The window.** A site stays in learning for at least 28 days. The window also stays open until it holds both shifts, a launch and a recovery, a maintenance window, and a 90-day credential rotation. Guardian's two-phase switching keeps it there until Fleet Operations and the Security Team switch it to protecting together.
- **The tuning.** *Traces to NE-3.8.2.* The zones that command aircraft use Guardian's Strict approach, which holds each node to its own learned behavior. Site services use Adaptive, which judges deviations across the zone, since its peers change with every host that joins the site. Every zone keeps the HIGH security profile. A conversation is compared once it has 168 hours of history, and it alerts beyond four standard deviations of its hourly mean. One present in 95 percent of its hours alerts on a silent hour.
- **The alerts.** Every deviation goes to the fleet operations watch, which the shift lead sees on the site's operations console while the Security Team's on-call analyst is paged. Each names the conversation, the process its zones carry, and whether the maintenance window was open. No alert drops a session, shuts a port, or isolates a device.
- **Re-profiling.** A profile changes only from an approved change record, never from alert noise. The record under `infra/network/ot-reprofiles/` lists what the change was expected to add and what the sensors raised. Fleet Operations closes each expected alert as a change, so Guardian learns that object alone. A change too broad for that returns the zone to learning for at most 14 days. Anything the change record does not explain blocks the re-profiling until the Security Team settles it.

A mute rule that silences a learned-behavior alert names one alert type between two hosts, its reason, its change record, and its review date. A process alert is never muted in a zone that commands aircraft. No mute rule is in place. The rate profile leaves out every hour of a conversation that drew a finding not closed as explained, so a deviation enters it only once someone explains it. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_profiles.py) holds the register to the zone model, the sensors, the report, the detections, and the re-profiling records.

**PNT integrity monitoring.** *Traces to NE-3.9.1 to NE-3.9.3.* Each aircraft's GNSS signal and solution quality is profiled and checked for spoofing and jamming, under the [PNT register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/pnt.yaml). The receiver reports its satellite count, dilution of precision, carrier-to-noise level and spread, gain control level, and any jump in position, velocity, or clock. A nightly report keeps each aircraft's percentiles over 30 days of flight. Each record is held to its aircraft's profile with the register's margins, or to the register's defaults until 20 flight hours have formed a profile.

The navigation system also reports how far its GNSS solution sits from its inertial solution, beside the bound its own error model predicts. Divergence beyond that bound is an indicator, so KESTREL reads the tolerance rather than deriving it. Each station compares its GNSS time with the site's SyncServer within 1 ms, and with the data center's within 5 ms while the conduit is up. The station alarms on its console first. The Splunk detections carry the metric and its value to the fleet operations watch within two minutes. Nothing commands a receiver, an antenna, or a navigation system. The aircraft's degraded-navigation mode is entered only by its own navigation filter. Fleet Operations validates every indicator and that mode on the bench before the first site flies under this monitoring, injecting interference by cable inside a shielded enclosure. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_pnt.py) holds the register to the detections, the profile report, and the time register.

**OT telemetry.** *Traces to DE-2.8.1 to DE-2.8.3.* Ground segment records reach Splunk on one common schema, which the [OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml) defines. The sensors report to the Central Management Console in the IT/OT DMZ, which the Nozomi add-on polls, so collection never places traffic on a site's network. The stations and site appliances send their own audit logs to the DMZ's relays, where a [translator](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot_normalize.py) maps each line onto the schema. Each record names its device from the OT device register by host name or hardware address, never by address alone. A line the translator cannot read is still forwarded as an unknown event with its hash. The datalink command and telemetry payloads are encrypted, so the sensors decode only their frame headers. Those payloads are recorded here as undecodable and are not counted as coverage. The payload processing workstation's legacy log has a translator built and tested now, and it is deployed only if the AO re-dates CCSD tailoring action 3.

**Platform-native detection tuning.** *Traces to DE-1.1.1 and DE-1.1.4.* The cloud provider's, the directory's, and the endpoint platform's own detection services are tuned in two places, both held in the [native detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/native.yaml). First, each service's severity threshold decides which of its alerts become Splunk findings. Defender for Resource Manager, Defender for Identity, and Entra ID Protection raise Medium and High, and the rest raise every severity. Alerts below a threshold stay searchable for hunting. Second, a Defender for Cloud suppression rule dismisses one alert type for named entities, and only after the weekly detection review shows the alert is known-good. Each rule is recorded in the register and listed here by its ID in the same merge request, with its reason, approver, and change record. A rule expires within 180 days, and the Security Team (ISSM) approves its renewal. None is in place today. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_native.py) in the Validate infrastructure workflow fails on a service whose code is missing, a subscription no root covers, a threshold its detections do not apply, or a suppression past its limit.

**Alert quality.** *Traces to DE-1.1.4.* Each Monday a report counts every rule's findings over 30 days by how they closed, how many shared an incident with another rule, and how long analysts took. The [quality script](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/alert_quality.py) proposes one action for each rule that crosses a threshold, and the weekly detection review decides it. A rule whose false positives reach half its findings is rewritten or suppressed. A rule whose findings mostly share an incident with another rule is merged with it. A rule whose findings were all explained, with no incident, moves to the review queue. A rule with fewer than 10 findings in the window is left alone.

**Detection coverage review.** *Traces to DE-1.1.2.* The [coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml) lists every MITRE ATT&CK and MITRE ATLAS technique the threat models name, as covered, partial, or uncovered, with what raises it. Each entry also says whether its coverage is asserted from documentation or demonstrated by emulation. The Security Team reviews it each quarter and records the counts. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_coverage.py) derives the techniques from the design gate snapshots, so a new model's techniques fail the workflow until the statement takes them in. It also fails on a detection that does not exist, or a review more than 100 days old.

**Detection gaps.** *Traces to DE-1.1.3.* Every technique the coverage review finds uncovered belongs to one open gap in the [coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml). Each gap names its owning team, its due date, and one of four closures. A custom rule is written over telemetry KESTREL already collects. A new telemetry source is added first, then a rule over it. A new detection product is a native service held in the [native detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/native.yaml) until it can be turned on. An acceptance is an entry in the program risk register, carried on the POA&M. The weekly detection review tracks each gap to its due date, and a gap closes when its techniques name what now detects them. The check fails on an uncovered technique in no open gap, an open gap past its due date, or a closed gap whose technique is still uncovered.

**Detection coverage view.** *Traces to DE-1.1.5.* The KESTREL Detection Coverage dashboard in Splunk renders the coverage statement against MITRE ATT&CK, ATT&CK for ICS, and MITRE ATLAS. A lookup built from the statement feeds it, so the view and the statement cannot differ. Each technique shows what detects it, whether its coverage is asserted or demonstrated, the emulation record that demonstrated it, and the open gap that holds it. A technique counts as demonstrated only once Adversary Emulation and Detection Validation files its record. The Security Team opens the view at each coverage review, and the CSSP's readers see the same view.

**Breach and attack simulation.** *Traces to DE-1.2.1.* AttackIQ Enterprise runs KESTREL's technique library each month from a test point in the data center, under the [emulation record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml). Three assessments cover the data center hosts, identity, and the cloud control plane, and each scenario names one technique from the coverage statement. The test point is built like any RHEL server and sits in the non-production device group. No test point runs on Tier 0, the fleet, or AKS, and destructive techniques run only in simulated mode. After each run, a detection engineer exports the platform's results and the run's alerts. The [scoring script](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/score.py) then marks each scenario detected, late, or missed against the detections the statement names.

**Adversary emulation campaign.** *Traces to DE-1.2.2.* Once a year the penetration testing provider emulates one actor the threat landscape tracks, from that actor's documented tradecraft. The ISSM scopes it, and the owning teams agree the rules of engagement and the stop conditions before it starts. Only the ISSM, the owning teams' leads, and the provider know the window, so the Security Team and the CSSP work it as they would work an intrusion. The provider records every action to the minute, so each miss is matched to the telemetry before it ages out.

**Purple team sessions.** *Traces to DE-1.2.3.* Twice a year, the detection engineers and a CSSP watch officer run techniques together with the timeline shared. A technique that does not alert is diagnosed, its rule is fixed through a merge request, and the technique runs again before the session ends. Sessions take the techniques the platform cannot run, such as those inside the pipeline and the clusters, and stage them in Platform Dev/Test. A session does not replace the unannounced campaign, which measures the program as it operates.

**Detection findings.** *Traces to DE-1.2.4.* Each missed or late detection becomes a finding in the emulation record and a ticket in the Security Team's detection backlog, with its owner, technique, cause, and due date. A miss of a technique the coverage statement calls covered is due in 30 days, and every other miss or late alert in 90. A miss of a technique an open coverage gap already holds is recorded against that gap instead. A finding closes only when a later run executes its technique again on the same test point and the detection fires in time. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_emulation.py) holds each finding to its run and each closure to its re-run.

**AI technique emulation.** *Traces to DE-1.2.5.* Once a year, the jailbreak harness runs the MITRE ATLAS techniques the threat models name against each use case's ML Dev/Test deployment, with PyRIT driving and garak confirming. Each attempt is scored like a platform scenario, against the detections the coverage statement lists. The AI red team's exercises are scored the same way from their timed transcripts. Techniques that act on training or the supply chain go to the purple team instead.

**Behavior analytics.** *Traces to DE-1.6.1 and DE-1.6.2.* Splunk Enterprise Security profiles every person account and every non-person entity, under the [behavior register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/behavior.yaml). The PSO, program counsel, and the privacy officer approved the population, retention, and visibility before profiling started. Each profile keeps 120 days of a principal's authentications, destinations, sources, and active hours, so a quarter's close is part of normal behavior. A principal with under 30 days of history is scored against its peers only. Each night the day's signals add to a running score, after yesterday's score is multiplied by a decay of 0.7.

| Signal | Weight |
|---|---|
| Volume more than three standard deviations above its own average | 20 |
| Three or more destinations it never reached in the window | 20 |
| A source it never came from in the window | 15 |
| Activity outside its usual first and last hour | 10 |
| Volume above five times its peer group's average | 15 |
| A read a data lake zone refused | 20 |

A running score of 40 places a principal in the review tier, which the Security Team lead reads each working day. At 70 the Security Team investigates. A non-person entity then raises a finding, and for a person the reviewers receive a mail that names no one. At 100 the Security Team lead refers a person to the PSO. A person's score never raises an Enterprise Security finding, and only the reviewers' role may open the behavior view. Weights and tiers change only by merge request after the weekly detection review.

**OT anomaly content.** *Traces to DE-1.7.2.* The Security Team writes the ground segment's anomaly detections over the normalized OT records, under the [OT telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-telemetry.yaml). Each one reads an OT event beside the identity, endpoint, or network records around it, so a station anomaly is seen in the context of who caused it. Every one is read-only, searches only the schema's fields, and goes to the fleet operations watch with no automated action. Fleet Operations and the Security Team tune them in the quarterly command rule review. A check fails on a rule that names a field or event type the schema lacks, or one routed anywhere but the fleet watch.

**Correlation and entity resolution.** *Traces to DE-1.3.1 and DE-1.3.2.* Every telemetry source lands in Splunk Enterprise Security, the one surface where KESTREL correlates. The [correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml) names each kind of entity a rule joins on and the forms sources write it in. Enterprise Security's asset and identity lookups map every form to one entity, so an account named by its user principal name, its sAMAccountName, and its down-level name counts once. The renderer writes the lookups for hosts, segments, non-person entities, and break-glass accounts from KESTREL's own registers, and a nightly report writes the people from the directory. Two engines correlate. Defender XDR joins the endpoint, directory, and cloud sign-in alerts it receives into incidents, and Enterprise Security raises one finding when an entity draws findings from two security domains in a day.

**Threat intelligence enrichment.** *Traces to DE-1.3.4.* The triage playbooks add a threat context field to every finding as it is raised. It carries the matched indicator's STIX ID, source, and expiry, and the actor, campaign, and malware family the CSSP's collection relates to it. Enrichment adds context and never a verdict. No playbook closes, suppresses, or lowers a finding because of a reputation score or a missing match.

**Indicator confidence tiers and aging.** *Traces to DE-1.3.5.* The [indicator feed register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/ioc-feed.yaml) sets two tiers by vetted confidence. An indicator at 80 or above is blocked at the hub firewalls, the resolvers, and Defender for Endpoint. One from 50 to 79 raises an alert on a match but blocks nothing, so a doubtful indicator never cuts a connection a mission team needs. Every indicator keeps the valid_until vetting gave it and retires at the first hourly run after it passes. Only a later hand-off of the same observable renews it, and the feed keeps the higher confidence of the two. An indicator naming a KESTREL address or name is never sent to a blocking platform, and the analyst is told. Enterprise Security takes every indicator in its local threat intelligence collections, since its documentation says it does not yet read the pattern inside a STIX indicator.

**Detection rules as code.** *Traces to DE-1.3.3 and DE-1.3.6.* Every detection rule is YAML in `infra/splunk/detections/`, and no rule is written in the console. A merge request needs a Security Team code owner's approval. After the merge, the protected [deploy job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/detection-content.gitlab-ci.yml) backtests each changed rule over 30 days of retained telemetry. It promotes the set only if every rule ran and stays within its severity's daily budget. Each finding carries its rule's version, so a rule that stopped firing traces to the change that altered it, and a revert merge request redeploys the previous version. The Security Team writes its own rules for the gaps the coverage review names and the techniques the threat models name, and the register records the input behind each one.

**AI and agent detection rules.** *Traces to DE-1.3.7.* The Security Team writes rules for the techniques the threat models name against the AI estate, in [`ai-agent-threats.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-agent-threats.yaml). They read the agent action records, the AI gateway's serving findings, and its logged prompt checks, which carry each request's verdicts but never its text. Content-pattern rules match known attack text, such as instructions inside a tool call's parameters or encoded data leaving through them, seeded from the Agent Threat Rules categories. Pattern rules miss a rephrased attack, so behavioral rules read what an agent did. They raise a tool call outside an agent's pattern, a delegation chain that does not start with the session's person, and a secret read followed by egress in one session. Each rule names its MITRE ATLAS techniques in the [correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml). A check fails a rule with no technique, a set with only one kind, or an agent behavior the design names with no rule. The rules are reviewed whenever a threat model adds an AI technique.

**AI-assisted rule drafting.** *Traces to DE-1.3.8.* An analyst may send a threat intelligence report to the alert triage service's rule drafting task, under the AI/ML Governance Charter's Section 7. The task returns draft rules, each quoting the report passage for the behavior it detects and carrying an event it must fire on and one it must stay quiet on. [`drafting.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/drafting.py) marks a draft unverified when its quote is not in the report, or when the report does not give its technique. It does the same when its search reads an index Splunk does not collect, or writes anything. The ISSM or an ISSO accepts or rejects each draft within 14 days in the [drafting record](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/drafts.yaml). An accepted draft enters the rule store only through a merge request and the deploy job's backtest, like any other rule, and the rule carries the draft's ID. Analysts still write rules without the assistant, which is the fallback.

**Threat hunting.** *Traces to DE-1.4.1 to DE-1.4.3 and DI-5.4.3.* The Security Team hunts each month for activity the rules miss, under the [hunt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/hunts.yaml) (`infra/detection/hunts.yaml`). Each hypothesis states what an adversary would have had to do in KESTREL's architecture and what telemetry would refute it. Hypotheses come from the threat landscape register, the coverage gaps, and the threat models, and the CSSP's intelligence feeds all three. The backlog is ranked by the consequence of the technique times the confidence that today's rules would miss it, and that confidence starts from the coverage statement. Each cycle hunts at least the highest-ranked hypothesis whose telemetry KESTREL collects.

**Running a hunt.** Enterprise hunts run in Splunk Enterprise Security across the cloud, the data center, and identity, with their queries under `infra/detection/hunts/`. Endpoint hunts run in Defender XDR advanced hunting, with their queries under `infra/endpoint/queries/`, and read at most the 30 days it keeps. Ground segment hunts read only the passive sensor and firewall sources, so a hunt never touches fleet equipment. Every hunt is recorded, including one that finds nothing, with its queries, the sources it searched, and its window. A confirmed finding goes to the IRP as an incident, and an endpoint finding also goes to Endpoint Response for containment.

**Closing a hunt.** A hunt that finds a durable, repeatable signal ends with a detection rule that reaches Enterprise Security through the rule pipeline above, and the correlation register names the hunt as its input. A blind spot is closed by a rule, or handed to the open coverage gap that adds the missing telemetry. Any other signal no rule can raise is recorded with the reason, so the backlog does not hunt the same ground again. The ISSM reviews each closure. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_hunts.py) in the Validate infrastructure workflow fails on a misranked backlog, a query that reads what its hunt did not record, or a signal with no rule.

---

## 12. DNS and Email Authentication Architecture

*Traces to NE-3.3.1 to NE-3.3.4, NE-3.4.3, NE-3.5.1 to NE-3.5.3, and NE-3.6.3.*

**Resolvers.** Infoblox NIOS appliances resolve for the data center and the alternate site. A pair of NIOS virtual appliances in Platform Prod, in separate availability zones, resolves for the cloud. Azure DNS holds only the private zones. Hosts may use no other resolver. The hubs block outbound DNS, DNS over HTTPS, and DNS over TLS to anywhere else. The [DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml) names every member and its role, and the [`dns_security` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_security) sets the Grid from it. Recursion answers only KESTREL's own ranges.

**Outside names.** The resolvers have no path to the internet's root servers. They forward only the outside zones the register lists, each tied to a rule base rule whose destinations live under it, to DoD's resolvers over the `f29-dns-forwarding` rule. Every other outside name gets no answer, and every query is logged. A local response policy zone answers NXDOMAIN for public encrypted resolvers, so no host can resolve one to bypass the Grid. A check in the Validate infrastructure workflow fails when a rule base destination has no forwarded zone, or a zone is forwarded with no destination under it. A new outside service therefore needs its zone added in the same change as its rule.

**Authoritative names.** KESTREL's public names sit in the zone `kestrel.mil`, delegated under the program's DoD parent zone, and point only at the access point's published addresses. The Grid Master holds the zone as a hidden primary in its own view, which answers no client. DISA's DoD secondaries serve it publicly, and DoD publishes its delegation and DS records. No KESTREL resolver answers for it publicly, so the authoritative and recursive roles stay separate. The zone is published once DISA approves the access point connection, which also registers its zone transfer path.

**Zone signing.** The public zone is signed with ECDSA P-384 and SHA-384 for both keys, the CNSA curve, with NSEC3 so its names cannot be walked. The key signing key rolls over automatically each year, and the zone signing key every 30 days by pre-publication. The KMP governs the signing keys, which never leave the Grid Master.

**Secure DNS.** Every resolver validates DNSSEC, and no zone is exempt. Resolver traffic across the circuits stays inside their IPsec tunnels, since the resolvers do not support encrypted transport between themselves. The resolvers' lookups to DoD's resolvers are cleartext DNS, protected by validation, and recorded as permitted cleartext in the insecure protocol register.

**Operating sites.** Each site runs its own pair of Grid members, which answer only the two zones they hold: the site's own names and the IT/OT DMZ's. The [DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml) sets each pair, and the `dns_security` role applies it with these settings:

- Recursion is off, and no forwarders are set, so the pair never asks anyone else.
- The root hints name only the pair itself, so an outside name has nowhere to go even if recursion were turned on by mistake.
- Only the site's own clients may query the pair.
- The Grid replicates both zones to the pair, which keeps answering while the conduit is down.

The pair is built and tested on the spare stations' bench in Phase 2, and at each operating site when the fleet integrates. A check in the Validate infrastructure workflow confirms each site has a pair, serves only its own clients, and holds only private names.

**Threat Defense.** *Traces to NE-3.5.1.* Infoblox Threat Defense feeds reach the Grid as response policy zones, pulled by zone transfer with TSIG over the `f29-dns-threat-feed` rule. No query data goes back to Infoblox. The data center and cloud members pull each feed, and the Grid serves it to every recursive member. The [DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml) lists the zones in the order the resolvers apply them:

1. The release zone, which lets a released domain resolve.
2. The CSSP's domain indicators, loaded by the Security Team as a local zone.
3. Infoblox's base feed of known malicious and compromised domains.
4. Its high and medium risk feeds, which carry suspicious, lookalike, and newly observed domains.
5. Its informational feed of newly observed emergent domains.

Every blocking zone answers with the sinkhole name rather than NXDOMAIN, so the host, the domain, and the time stay on record. A host that then tries to connect reaches the sinkhole address in the security monitoring segment, where the hub logs the attempt and Splunk raises it as critical. NIOS sets the order of policy zones only in Grid Manager, so the Platform Team applies the order there and confirms it after each change.

**Releasing a blocked domain.** A team requests a release in Jira Service Management with the business reason. The Security Team checks the domain and adds it to the register's releases, with its ticket, its approver, and an expiry no more than 30 days out. The `dns_security` role writes each release as a passthru rule and removes it once the register drops it. A release on a Tier 0 or DMZ asset needs the ISSM's approval. A check in the Validate infrastructure workflow fails when a release has lapsed, runs longer than 30 days, or lacks the ISSM's approval where it needs it.

**DNS abuse analytics.** *Traces to NE-3.5.2.* Splunk analytics read the resolvers' query records for tunneling, whether by long random labels or by many distinct names under one parent. They also look for bursts of TXT and NULL lookups, and for beaconing at a fixed interval. A parent domain whose normal traffic looks like abuse, such as a telemetry service, may be quieted for the named detections only, never for all of them. Each quieted parent is an entry in the DNS register with its reason and decision.

**Dangling records.** *Traces to NE-3.5.3.* The hourly inventory sync exports every record in KESTREL's zones and every address and host name a live resource answers on. The [dangling record reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dangling_dns.py) flags an address record whose address no live resource holds, and an alias to a provider-hosted name that no live resource answers on. It follows aliases within KESTREL's own zones. Each finding is a ticket to the owning team under Resource Decommissioning Governance, which retires the record. A record kept for a resource still being built is listed with its ticket and date, and is reported again once that date passes.

**Email.** KESTREL runs no email service, and the AO approved removing SI-8 (CCSD tailoring action 1). So it has no DKIM, SPF, or DMARC configuration.

---

## 13. Detection and Alert Data Retention

*Traces to DE-2.1.1 to DE-2.1.5, DE-2.2.1, DE-2.2.3, DE-2.2.4, DE-2.2.8, DE-2.3.1, DE-2.3.5, DE-2.5.1 to DE-2.5.4, DE-2.6.1, DE-2.7.1 to DE-2.7.3, DE-3.1.1 to DE-3.1.3, DE-3.2.1 to DE-3.2.3, DE-3.2.4, and NE-3.1.1.*

**The platform as code.** Splunk's layout, sources, and routing live in [`infra/splunk/`](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk), and a renderer writes the Splunk apps each tier reads from them. A change to any of them is a merge request like any other baseline.

- The [platform file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) sets the indexer cluster, the search heads, and the forwarding tiers, in FIPS mode, with every forwarder waiting for acknowledgment and verifying the indexers over TLS 1.2. Planned volume stays within 80 percent of the license.
- The [source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) names, for each source class, its logging outcome, path, index, parser, and the CIM data models its records must fill. A connection counts as done only when a search of those data models returns its records with their entity fields filled.
- The [routing file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/routing.yaml) gives each severity its suppression window and its queue. Every detection raises a finding with the records that produced it, and the platform's own health detections watch the cluster and the forwarders' queues.
- A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) in the Validate infrastructure workflow ties the three together, and confirms the rendered apps match them.

**Resource logging.** The [resource logging initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-resource-logging.json) is assigned at the KESTREL management group. It deploys a diagnostic setting that sends every log to the security workspace on each data service, vault, registry, and container group that lacks one. Its definitions are copied from Microsoft's built-in definitions, and remediation tasks bring existing resources into line. SQL servers also have auditing turned on to the workspace. The AKS module sends each cluster's API server audit log, and a policy reports any cluster without it. The edge sends every WAF and access record. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) confirms every managed service in the integration register is covered.

**Data service classes.** *Traces to DE-2.2.5 to DE-2.2.7.* The [data service class register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/data-services.yaml) sorts every data-bearing service into a class and names the definition or module that turns on its audit. Because each definition deploys on creation, a new store inherits its audit setting at provisioning, however it is created. Three rules apply. First, a NoSQL store records every operation category its engine exposes, since such engines log requests rather than statements. Second, a service type KESTREL has not adopted has no definition, so the first one created fails the check until the Platform Team adds one. Third, a service with no audit stream is listed with its compensating record, and holds mission data only after a board decision. Azure Cache for Redis is the one such service today, with no audit stream beyond a connected client list. Its compensating record is Entra ID sign-in with access keys disabled and the calling application's own data access events. The Platform Team enumerates the data services each quarter from the Resource Graph export, and the [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_data_services.py) fails on any discovered type outside a class.

**Network logging.** The network's logs follow three paths, each held as code.

- Every spoke's and the hub's virtual network has a VNet flow log, written to Platform Prod's flow log storage, with traffic analytics to the security workspace. The [logging root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/main.tf) builds the workspace, its export to an Event Hub for Splunk, and the storage account. That account holds the one [policy exemption](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/exemptions.yaml), approved as CCB-2027-022, and its conditions are tested on every plan.
- Panorama sends every firewall's traffic, threat, URL, WildFire, data, decryption, authentication, configuration, and system logs to the forwarders over TLS, through the `kestrel-splunk` log forwarding profile every rule carries.
- The [DNS logging role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dns_logging/defaults/main.yml) turns on query and response logging at the Infoblox Grid level and sends it over TLS, from each member's LAN interface.

Flow logs are not sampled. They cover traffic inside each virtual network as well as between them, are kept 30 days in storage, and reach the workspace every 10 minutes. Each syslog source has its own TLS listener on the data center's forwarders, accepting only its senders' networks. The daily key job turns every flow log off and on after rotating the flow log key, since a rotation stops them.

**Infrastructure and identity logging.** Every subscription and the Entra ID tenant send their control-plane and identity logs to the security workspace, which sits in a subscription of its own. A policy in the resource logging initiative gives each subscription its activity log setting, and the logging root sets the tenant's. On premises, each source's path is set in the [source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml):

- The domain controllers and KVM hosts run universal forwarders. The deployment server gives each host its source's inputs and its own site's outputs, so the alternate site's hosts send to the alternate site's forwarders.
- The APIC, the CyberArk vaults and session managers, and the management controllers send syslog over TLS to their own listeners. The controllers use a Redfish event subscription, and they verify the forwarder's certificate.
- The [domain controller audit policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dc_audit_policy/defaults/main.yml) records every sign-in, Kerberos ticket, lockout, and account, group, and directory change, with failures as well as successes.

The Splunk check fails any infrastructure or identity source marked configured without its path in code, and any forwarder whose inventory group is missing or empty. A change class a platform cannot record is listed here with the reason, and none is known today.

The rule base names the ports these logs use. TLS hides syslog's contents, so the firewalls identify it as ssl, whose default port is 443. The F10 and F43 rules therefore allow Splunk's listener and receiving ports explicitly, and the rule base check confirms they cover every listener.

**Network telemetry coverage.** The [network telemetry register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/network.yaml) names the sources each kind of segment must send. Cloud spokes and hubs send VNet flow logs and firewall logs, and the data center sends firewall and sensor logs. A segment that sends less, or expects no traffic, is listed there with its reason. The renderer writes a lookup that tags each flow and threat record with the segment at each end, and a detection raises any segment that expects traffic and has sent none for an hour. The Splunk check fails a segment with no telemetry, an exception with no reason, or a traffic source the lookup does not map.

**Host and endpoint logging.** Every server and privileged access workstation runs a Splunk universal forwarder in FIPS mode, installed by the [forwarder role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/splunk_forwarder). The role runs in each server image, which leaves the forwarder unenrolled, and in the enrollment playbook for every existing host. The deployment server gives each host the inputs its source classes name.

- Windows hosts send their Security, System, Application, PowerShell, and Defender Antivirus operational logs. The forwarder runs under its least-privileged virtual account, in the Event Log Readers group.
- The [Windows audit policy role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/windows_audit_policy/defaults/main.yml) sets the subcategories the Windows Server STIG requires, with process creation and its command line. Script block logging is on for every Windows host, not only likely targets, because the STIG requires it on every host. The domain controllers' policy stays a superset of it.
- RHEL hosts send their audit, authentication, system, and cron logs. The [audit rules role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/linux_audit_rules/defaults/main.yml) adds rules that watch the endpoint sensor, the forwarder, time, crypto policy, and SSH settings to the STIG's rules, and confirms the STIG's keys are loaded. Removing a rule is a merge request like any other baseline change.
- Each RHEL host writes a Defender for Endpoint health report every 15 minutes, which the forwarder sends. Detections raise an unhealthy sensor, a missing report, and a cleared audit log.

The Splunk check confirms every host the sensor reaches also has a forwarder, that the inputs two source classes share agree, and that the audit policy covers what the detections read.

**Identity log retention.** Entra ID keeps its own sign-in and audit logs for 30 days, and the security workspace keeps them 90. Neither is the record. Splunk holds every identity record under the tiers below, so sign-ins and identity changes stay searchable for 12 months and are kept for 30. That covers an investigation reaching back a full year, and the archive covers OMB M-21-31's 30 months. The Security Team confirms the period each year with the restore test.

**Tiers.**

| Tier | Where | How long | Why |
|---|---|---|---|
| Hot | Splunk indexers' fast storage | 90 days | Most investigations look back no further |
| Cold | Splunk indexers' slower storage | Months 4 to 12 | Still searchable without a restore, at a slower query speed |
| Archive | StorageGRID with S3 Object Lock, in compliance mode | Months 13 to 30 | Restored on request, taking up to one business day |

Security logs therefore stay searchable for 12 months and are kept for 30 in all. That is KESTREL's AU-11 parameter, with OMB M-21-31 as the benchmark. The Security Team measured cold search speed and archive restore time before setting the tier lines.

**How the tiers are held.** The [platform file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) sets the tier lines, and the renderer writes each index's limits from them. Splunk moves a bucket from hot to cold storage when an index's hot path is full, not when it reaches an age. Each index's hot path is therefore sized to hold 90 days of its planned volume, and its cold path the rest of the year, with a quarter's headroom for growth. Each index's total limit is set to the sum, since Splunk deletes the oldest data once an index passes it, even inside the year. Buckets freeze at 365 days and are deleted, because the archive already holds them. The Splunk check fails any index whose limits cannot hold a year of its planned volume, and any indexer whose volumes cannot hold the limits. The quarterly sizing review measures real volume and corrects the plan.

**The archive.** The archive is the object-locked copy Section 15 describes. Ingest actions on the indexers write every record to StorageGRID as it arrives, as compressed line-delimited JSON partitioned by day and sourcetype. The bucket's default retention holds each object 913 days, 30 months, in compliance mode. A restore reads the requested days and sourcetypes back into a temporary restore index, which the Logging Administrators create for that restore and remove once it is closed. Restored records count against the ingest license, so a restore is limited to the window an investigation or the annual test needs.

**External forwarding.** Every index also goes from the indexers to the CSSP, under the IRP's Section 8. The CSSP keeps that copy 12 months under its service agreement. KESTREL counts no outside copy toward its retention, because a copy KESTREL cannot restore or verify cannot prove the record still exists. A forward to any other destination, such as a mission partner's archive, is added only after its owner confirms in writing how long it keeps what it receives.

**Restore test.** Each year the Security Team restores an archived sample and searches it, recording the time taken. A failed test is a finding under Configuration Monitoring.

**Alert records.** Alerts, detection results, and analyst dispositions are kept for 3 years, longer than the logs. They are small, so the longer period costs little. Each alert record carries enough to stand alone after its logs age out:

- The detection rule and its version
- The asset's owner, team, and criticality
- The fields that matched, and the time window
- The analyst's disposition and its reason
- The incident record it led to, if any

Incident records follow the IRP's retention terms. Where the IRP or a POA&M item requires longer, the longer period governs. All telemetry also goes to the CSSP, which keeps its own copy under its service agreement.

**How alert records are kept.** *Traces to DE-3.2.4.* The [platform file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) sets the alert period, and the renderer gives Enterprise Security's notable and risk indexes, and KESTREL's alert record index, 3 years before they freeze. Each detection's findings carry the version of its rule, a hash of the rule's definition, so a record names the rule as it stood when it fired. Each night a report writes every finding an analyst dispositioned the day before to the alert record index, with the five items above. The object-locked copy takes these indexes as it takes every other. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_alert_retention.py) fails if the period falls below 3 years or the logs' year, if an index freezes sooner, or if a record would lose one of the five items. The Security Team reviews the period each year with the restore test, against the IRP's terms and any POA&M item still open.

---

## 14. Maintenance

*Traces to DI-2.4.1, DI-2.4.2, DI-2.4.3, and DI-2.4.4.*

These procedures cover maintenance of every KESTREL IT asset at the data center and the alternate site. Fleet maintenance follows them from Phase 3, inside Fleet Operations' weekly windows. The cloud provider maintains the cloud hardware under its provisional authorization. IT Operations owns these procedures and reviews them each year.

**The record.** Every maintenance action is one Maintenance request in Jira Service Management, defined in [`infra/maintenance/workflow.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/workflow.yaml). It names the assets, the work, who does it, the escort, each tool, the window, any component removed, and the post-maintenance check. It moves from Requested to Approved, In progress, Post-maintenance check, and Closed, and each step has a gate. Maintenance that changes a component's configuration also links a change record under Section 2, so its security impact is assessed there.

**Scheduling and approval.** The owning team's lead approves each request before its window opens, and Tier 0 maintenance also needs the Platform Team lead. Work starts only inside the approved window.

**Who may do it.** KESTREL's own staff do most maintenance. A supplier engineer is escorted on site at all times by KESTREL staff cleared for the facility. Before an engineer without a clearance works on a component, its storage is removed or sanitized, and the record says which. Supplier remote sessions run only through the vendor host pool under Access Process for Third-Party Support (`ID-4.7`), not under a maintenance record.

**Tools and media.** Only a tool in the [approved tool list](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/tools.yaml) may be used. The Security Team approves each entry and reviews it each year. Every tool is inspected at the media intake station before each use, and media is scanned for malicious code there. A tool that can hold program information leaves the facility only in one of four ways:

1. Sanitized with Blancco, with the certificate on the record.
2. Destroyed on site.
3. Never, since it stays in the maintenance cage.
4. Under an exemption the ISSM approved and the list records, such as a supplier laptop leaving once its escort confirms nothing was copied to it.

**Repair off site.** Failed drives stay on site and are destroyed. Any other component leaving the facility has its storage removed and kept, since Media Protection Procedures Section 3 destroys any KESTREL drive before it leaves. HSMs are zeroized before shipment. The record cannot pass its post-maintenance gate until each removed component's certificate or destruction record is attached.

**After maintenance.** A compliance scan confirms each component is back on its baseline, and the owning team confirms each control the maintenance touched still works, before the record closes. A spare used for penetration testing is reimaged and re-verified before it returns to the pool.

**Support and spares.** Each component whose failure the mission cannot absorb has an entry in [`infra/maintenance/support.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/support.yaml). The entry names its supplier, its support agreement's replacement time, and the spares held at each site. Its recovery objective comes from the business impact analysis, and the faster of the agreement and the spare, plus the rebuild, must fit inside that objective's recovery time. Where an agreement cannot meet it, a spare is held on site, and the alternate site holds its own. IT Operations reviews the entries each year against the agreements. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/check.py) holds the three files to these rules on every change.

---

## 15. Audit and Accountability Procedures

*Traces to DE-2.1.6, DE-2.2.2, DE-3.3.1 to DE-3.3.3, and DE-3.4.1 to DE-3.4.5.*

These procedures carry out the audit and accountability policy the program manager issues, across every logging outcome. The Security Team owns them and reviews them each year, and after any change to the logging platform.

**Choosing what to log.** Each source class in the source register names the events it must carry and the CIM data models they fill. A new component joins only once its source is in the register with a path in code. The audit policy on each platform records failures as well as successes, so attacks that fail show in the logs.

**Collecting it.** Records go to Splunk over TLS, by the paths Section 13 sets, and never to a store the producing account can change. A source is connected only when a search of its data models returns its records with their entity fields filled.

**Keeping it.** Records follow Section 13's tiers. An investigation, a legal hold, or a POA&M item that needs a record longer extends its retention, and the extension is recorded with the case.

**Protecting it.** No Splunk role holds the delete capability, so no one can remove an indexed record through Splunk. Every search, export, delete attempt, and configuration change in Splunk, retention included, is recorded and copied from every Splunk server to the CSSP, which no KESTREL administrator controls. The cloud log stores' reads, retention changes, purges, and export changes reach Splunk, which the Azure administrators do not control. A detection raises a High finding on any change to a log store's retention, deletion, or export, and the analyst matches it to its merge request. Every index hashes each 128 KB slice of its records with SHA-256 as it writes them, so a later change shows when the integrity check runs. The Security Team runs that check with each annual restore test, and on every record an investigation relies on. A copy of every record also goes to a StorageGRID bucket under S3 Object Lock in compliance mode, held for 30 months, which no account can shorten or lift, the storage administrator's included. The pilot on the built grid confirmed that Splunk's uploads meet Object Lock's checksum rule. The CSSP keeps its own copy as well.

**Who administers it.** Only the Logging Administrators, named Security Team members, administer Splunk, its retention, and its servers' operating systems. They check out the Splunk administrator accounts from the logging safe under ISSO dual control. Every other group that administers data center or alternate site servers excludes the logging servers, and the role check enforces this. Tier 0's Owner role at the management group reaches the security workspace, which only stages Azure logs on their way to Splunk. It does not reach Splunk, which holds the record. Splunk's local admin account is the break-glass account for when sign-in through Entra ID fails, and every use raises a High finding that an ISSO reviews.

**Keeping time.** Records from different sources correlate only if their clocks agree, so every on-premises host takes time from KESTREL's own servers. The [time register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml) names two GNSS-disciplined SyncServer time servers, one at each site, so the secondary shares no power or network path with the primary. The data center's server compares itself against DoD's authoritative time service, and the alternate site's against the data center's. The [time_sync role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/time_sync) sets every client from the register:

- Every RHEL host runs chrony alone, pointed at both servers, comparing at least once a day, and neither serving time nor accepting remote commands.
- The domain controller holding the PDC emulator role takes time from both servers. Every other Windows host follows the domain hierarchy, and none takes time from a hypervisor.
- Cloud workloads take the host's time from Azure.

The network devices, the management controllers, and the ground segment are not yet set, and the register names when each joins. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_time.py) holds the register to the rule base, the segment plan, and the inventory.

**Watching for drift.** *Traces to DE-3.4.5.* No host's clock may drift more than 500 ms from KESTREL's time servers. The tolerance comes from what correlation needs. The closest-spaced events KESTREL correlates, such as a sign-in and the action it enables, are often under a second apart. Two hosts each within half a second of the servers differ by at most a second. Each side measures its own drift:

- Every RHEL host's chrony logs each clock update with its offset, and Splunk reads that log.
- Every Windows host runs an offset probe every 15 minutes, which measures against both servers with w32tm and writes the result where Splunk reads it.
- Cloud workloads keep the provider's time, which KESTREL cannot probe. A cloud record stamped more than 1,000 ms after Splunk indexed it came from a fast clock, and that raises a finding.

A host beyond the tolerance, or one that has sent no measurement for 48 hours, raises a finding for the Platform Team member on operations duty, who restores its sync path within the business day. The 48 hours outlast chrony's longest polling interval, about 18 hours, so a healthy host is never called silent. The [time register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml) holds the tolerances, and the check fails if the detections use any other.

**Timestamp format.** *Traces to DE-3.4.4.* Every record must carry UTC or an explicit offset, so events from different zones sort correctly across daylight-saving changes. The [timestamp register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/timestamps.yaml) records each source's format. A source that writes time with no zone, such as rsyslog's default file format or a firewall's syslog, has its device clock set to UTC, and Splunk reads its records as UTC at ingest. Local time with no offset is never accepted. KESTREL requires sub-second timestamps, and the register flags each source that records only whole seconds with the reason it is accepted. The indexers apply the same parsing as the forwarders, since they parse what the universal forwarders send. A detection raises a finding whenever Splunk cannot read a source's timestamp.

**Reviewing it.** The detections in Splunk Enterprise Security review records as they arrive, and analysts work each finding from its queue. Log source health is checked every 5 minutes, under the Continuous Monitoring Plan.

**When logging fails.** A host that stops sending for an hour raises the Medium log source gone silent finding. A forwarder that cannot reach the indexers queues to disk, and a queue past half full raises a Medium finding. A down indexer raises a High one, and so does a blocked processing queue. An indexer partition 75 percent full raises a Medium finding. A full disk never overwrites records: the indexer stops writing at 50 GB free, and the forwarders hold new records in their disk queues until space is added, so the systems being audited keep running. Where a loss of logging cannot be fixed within a day, the ISSM tells the AO and records the gap in the POA&M.

---

## Appendix: Reference Data and Configuration Baselines

Each item below is living data that a system loads or checks, kept where its tool reads it.

**Baselines Under Configuration Control** *(DI-6.1.1)*: Every approved baseline, by configuration item class, generated from the [baseline register](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/baselines.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/check.py) in the Validate infrastructure workflow confirms each built baseline's files exist and its check runs in the workflow.

<!-- baselines:start -->
| Baseline | Class | Owner | Held in | Checked by | CMP section | Status |
|---|---|---|---|---|---|---|
| Landing zone modules and roots | Infrastructure and policy code | Platform Team | [`infra/landing-zone`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone) | `landing-zone/spoke` | 1 | Built |
| Azure Policy initiatives | Infrastructure and policy code | Platform Team | [`infra/policy/azure`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure) | `infra/policy/azure/check.py` | 4 | Built |
| OpenTofu plan rules | Infrastructure and policy code | Platform Team | [`infra/policy/opa`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa) | `opa test infra/policy/opa` | 4 | Built |
| Cluster admission rules | Infrastructure and policy code | Platform Team | [`infra/kubernetes/admission`](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission) | `verify policies/tests` | 4 | Built |
| Security monitoring platform as code | Infrastructure and policy code | Security Team | [`infra/splunk`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk) | `infra/splunk/render.py --check` | 13 | Built |
| Managed platform service baselines | Infrastructure and policy code | Platform Team | [`infra/policy/azure/platform-baselines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/platform-baselines.yaml) | `infra/policy/azure/check_platform_baselines.py` | 4 | Built |
| Single sign-on register and federation settings | Infrastructure and policy code | Platform Team | [`infra/identity/sso.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sso.yaml), [`infra/ansible/roles/adfs_federation`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/adfs_federation) | `infra/identity/check_sso.py` | 4 | Built |
| Storage and database baselines, with each data lake zone's bucket policy | Infrastructure and policy code | Platform Team | [`infra/storage`](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage) | `infra/storage/check.py` | 4 | Built |
| RHEL 9 and Windows Server 2022 server images | Golden images | Platform Team | [`infra/images/servers.pkr.hcl`](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/servers.pkr.hcl), [`infra/images/windows`](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/windows) | `packer validate` | 4 | Built |
| Container base images | Golden images | Platform Team | [`infra/images/containers`](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers) | `infra/images/check.py` | 4 | Built |
| VDI golden image | Golden images | Platform Team | [`infra/images/vdi`](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi), [`infra/landing-zone/vdi-images`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/vdi-images) | `infra/images/check.py` | 4 | Built |
| AKS cluster and namespace baseline | Host configuration | Platform Team | [`infra/landing-zone/modules/aks`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks), [`infra/kubernetes/baseline`](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/baseline) | `Validate the cluster baseline manifests` | 4 | Built |
| RHEL 9 and Windows STIG roles | Host configuration | Platform Team | [`infra/ansible/roles/stig_rhel9`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/stig_rhel9), [`infra/ansible/roles/stig_windows`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/stig_windows) | `ansible-lint --offline` | 4 | Built |
| Management controller baseline | Host configuration | Platform Team | [`infra/ansible/roles/bmc_hardening`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/bmc_hardening) | `tests/bmc-hardening-settings.yml` | 4 | Built |
| Privileged access workstation baseline | Host configuration | Platform Team | [`infra/ansible/roles/paw_baseline`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/paw_baseline) | `tests/paw-settings.yml` | 5 | Built |
| Device compliance register | Host configuration | Platform Team | [`infra/endpoint/device-compliance.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/device-compliance.yaml) | `infra/endpoint/check_device_compliance.py` | 5 | Built |
| SSH and RDP hardening and file transfer paths | Host configuration | Platform Team | [`infra/ansible/roles/remote_access_hardening`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/remote_access_hardening), [`infra/transfer/paths.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/paths.yaml) | `infra/transfer/check.py` | 4 | Built |
| Self-hosted PostgreSQL hardening role | Host configuration | Platform Team | [`infra/ansible/roles/postgresql_hardening`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/postgresql_hardening) | `tests/postgresql-hardening-settings.yml` | 4 | Built |
| Shared firewall rule base | Network configuration | Platform Team | [`infra/network/rulebase.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), [`infra/network/panorama`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama) | `infra/network/check_rulebase.py` | 8 | Built |
| Segment plan | Network configuration | Platform Team | [`infra/network/segments.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml) | `infra/network/check_segments.py` | 8 | Built |
| Approved-flow baseline | Network configuration | Platform Team | [`infra/network/flows.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml) | `infra/network/check_flows.py` | 8 | Built |
| Approved PPS baseline | Network configuration | Platform Team | [`infra/network/ppsm.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml) | `infra/network/check_ppsm.py` | 8 | Built |
| Data center fabric policy | Network configuration | Platform Team | [`infra/network/aci`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci) | `tofu -chdir=infra/network/aci test` | 8 | Built |
| Prohibited protocols, their replacements, and the cleartext each rule still permits | Network configuration | Platform Team | [`infra/network/insecure-protocols.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml) | `infra/network/check_insecure_protocols.py` | 6 | Built |
| Service restriction policy, the inbound services each asset type may offer and what enforces them | Network configuration | Platform Team | [`infra/network/service-restriction.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-restriction.yaml) | `infra/network/check_service_restriction.py` | 6 | Built |
| Per-application web application firewall policies | Network configuration | Platform Team | [`infra/network/waf.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml), [`infra/landing-zone/edge`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge) | `infra/network/check_waf.py` | 10 | Built |
| Recursive resolvers, response policy, and KESTREL's signed public zone | Network configuration | Platform Team | [`infra/network/dns.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), [`infra/ansible/roles/dns_security`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dns_security) | `infra/network/check_dns.py` | 12 | Built |
| Network device hardening baselines, management plane, and IPv6 disposition | Network configuration | Platform Team | [`infra/network/device-baselines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/device-baselines.yaml) | `infra/network/check_device_baselines.py` | 4 | Built |
| Intrusion prevention rule sets and modes | Network configuration | Platform Team | [`infra/network/threat-prevention.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml), [`infra/network/panorama`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama) | `infra/network/check_threat_prevention.py` | 4 | Built |
| Managed service firewalls and the sources each admits | Network configuration | Platform Team | [`infra/network/service-firewalls.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-firewalls.yaml) | `infra/network/check_service_firewalls.py` | 4 | Built |
| Tagging framework | Hardware and software assets | Platform Team | [`infra/inventory/tagging.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/tagging.yaml) | `infra/inventory/check_tagging.py` | 1 | Built |
| Asset inventory schema and discovery | Hardware and software assets | Platform Team | [`infra/inventory/assets-schema.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml), [`infra/inventory/queries`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries) | `infra/inventory/check.py` | 1 | Built |
| Application hosting baselines | Hardware and software assets | Platform Team | [`infra/inventory/hosting-baselines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/hosting-baselines.yaml) | `infra/inventory/check_hosting.py` | 4 | Built |
| Maintenance record, approved maintenance tools, and support agreements and spares | Hardware and software assets | IT Operations | [`infra/maintenance`](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance) | `infra/maintenance/check.py` | 14 | Built |
| End-of-support forecast and refresh plans | Hardware and software assets | Platform Team | [`infra/inventory/refresh.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/refresh.yaml) | `infra/inventory/refresh.py` | 3 | Built |
| Inventory, discovery, and tagging access | Hardware and software assets | Platform Team | [`infra/inventory/access.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/access.yaml) | `infra/inventory/check_access.py` | 1 | Built |
| Release runtime configuration baseline | Application and model releases | Platform Team | [`infra/kubernetes/runtime-baseline`](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline) | `infra/kubernetes/runtime-baseline/check.py` | 4 | Built |
| Container hardening benchmark, native build profiles, and their waivers | Application and model releases | Platform Team | [`infra/policy/hardening`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening), [`infra/policy/coding-standard`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard) | `infra/policy/hardening/check.py` | 4 | Built |
| Firmware version and patch-level baseline | Fleet devices and firmware | Fleet Operations | [`infra/network/ot-baselines.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-baselines.yaml) | `infra/network/check_ot_baselines.py` | 4 | Built |
| Governing plans and their runbooks | Governing plans and runbooks | Program Office | [`tools/github/wiki`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/wiki) | `tools/github/check_home.py` | 2 | Built |
<!-- baselines:end -->

**Firmware Version and Patch-Level Baseline** *(DI-3.5.3)*: The approved firmware for each fleet device model, held in `infra/network/ot-baselines.yaml` and recorded in Jira Service Management Assets. Fleet Operations proves each version on the spares in Phase 2.

**Host Firewall Rule Baseline** *(DI-5.3.3)*: Default-deny inbound rules per asset type, held in GitLab. Configuration Manager applies the Windows Defender Firewall rules, and Ansible applies the firewalld rules.

**Subnet Allocation and Segmentation Plan** *(NE-1.4.3)*: The address plan for every spoke, segment, and zone in every location. It is held in GitLab with the landing zone modules, and in Infoblox IPAM.

**Communication Requirements Mapping** *(NE-1.5.1)*: Each team's map of the flows its workloads need, held in GitLab. The allow rules on workload security groups, ACI contracts, and Cilium policies derive from it.

**Firewall Policies and Filtering Rules** *(NE-2.4.6)*: The shared Panorama rule base, held as OpenTofu in GitLab. Each ground segment firewall's rule set sits in Fleet Operations' repository.

**WAF Rule Set / Policy Configuration** *(NE-2.6.2)*: Application Gateway WAF v2's managed rule set, settings, modes, and each application's custom rules, held in [`infra/network/waf.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml) and built by the edge root.

**Allowed Data Flow/Protocol Definition (Diode)** *(NE-2.9.3)*: Not used. KESTREL has no unidirectional gateway, as Section 8 explains.

**Allowed Function Code/Command Allow-List** *(NE-2.11.2)*: The commands each station may send to its launch and recovery equipment, held in Fleet Operations' repository as custom App-ID signatures. It is built on the spares in Phase 2.

**Approved PPS Baseline / Ports, Protocols, and Services Matrix (PPSM)** *(NE-2.12.2)*: Every port, protocol, and service crossing a boundary, with its justification, Category Assurance List category, and approver, registered in the DoD PPSM Registry. The [matrix](Ports-Protocols-and-Services-Matrix) is generated from `infra/network/ppsm.yaml`, and a check in the Validate infrastructure workflow ties it to the rule base and the circuits on every change. The nightly drift job also compares the deployed rules with it, and a Splunk detection raises any session across a boundary on a port it does not register (NE-2.12.3). The Security Team recertifies every entry each year with its owning team, and each cycle's record is a file beside the baseline (NE-2.12.4).

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, approved version 1.0 in [CCB-2027-099](Configuration-Control-Board-Decision-Log), after the Security Team's review against the SADD. It approved version 1.1 in [CCB-2027-102](Configuration-Control-Board-Decision-Log) and [CCB-2027-103](Configuration-Control-Board-Decision-Log), version 1.2 in [CCB-2027-109](Configuration-Control-Board-Decision-Log), version 1.3 in [CCB-2027-116](Configuration-Control-Board-Decision-Log) and [CCB-2027-117](Configuration-Control-Board-Decision-Log), and version 1.4 in [CCB-2027-120](Configuration-Control-Board-Decision-Log), [CCB-2027-122](Configuration-Control-Board-Decision-Log), and [CCB-2027-123](Configuration-Control-Board-Decision-Log). It approved version 1.5 in [CCB-2027-126](Configuration-Control-Board-Decision-Log) and [CCB-2027-127](Configuration-Control-Board-Decision-Log), and version 1.6 in [CCB-2027-130](Configuration-Control-Board-Decision-Log) and [CCB-2027-133](Configuration-Control-Board-Decision-Log). It approved version 1.18 in [CCB-2027-203](Configuration-Control-Board-Decision-Log). It approved version 1.18.1 in [CCB-2027-204](Configuration-Control-Board-Decision-Log). Rules marked from Phase 2 or Phase 3 take effect when their components arrive, and each pending baseline in the appendix comes under this plan when it is built.

**Circulated To:** the Platform Team, IT Operations, Fleet Operations, the Security Team, every team lead, and the CSSP.

**Approval Date:** 2030-06-11.

**Stored In:** KESTREL's Confluence, in the governance space, which only KESTREL's staff and the CSSP can read. The page's version history is the record of each revision.

**Distribution:** A live copy of the plan is CUI, since it shows how every boundary is configured, and this copy is notional and unclassified. A live copy goes to the roles above, the CSSP, the SCA, and the AO, and leaves Confluence only as an export marked CUI.

**Modification Rights:** Only the Platform Team lead and the authors of the Fleet Operations and IT Operations sections may edit the page. A revision takes effect once the Configuration Control Board approves it and its version history row is added.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor, under CMP Periodic Review and Revision (DI-6.1.3). Each review compares every section with what is built, checks each section's traced activities against the board, and records its findings beside the activity's evidence. The first review was held in July 2028, early in Phase 2, and the next is due by 2029-03-27, a year after version 1.0's approval.

**Revision Triggers:**
- A change to how components are provisioned, such as a new landing zone module
- A change to a hardening baseline, such as a new STIG release
- A new configuration item class, or a pending baseline being built
- A change to the endpoint protection tools
- A new spoke, interconnection, or operating site
- The arrival of the IT/OT DMZ in Phase 2 or the fleet in Phase 3
- A change to a governing requirement
- A material finding from Configuration Monitoring or Device Compliance that cannot close without changing this plan
- A product substitution recorded in the Security Implementation Plan, for any product this document names
