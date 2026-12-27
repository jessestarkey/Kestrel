# Condition C4: The First Mission Data Live Confirmations, August 2030

> **Notional system.** KESTREL is fictional. This record shows what a program's live confirmations of board conditions hold. The confirmations were made on systems that do not exist here, so each result is Notional.

| Field | Value |
|---|---|
| Items | POAM-2030-006 milestone 1, and condition C4 of IATT-2028-EXT2 |
| Performed | 2030-08-05 to 2030-08-26, on the demo clock |
| Performed by | Each condition's owning team, in the order the open board conditions register ranks them |
| Booked by | The Security Team, which booked each window |
| Reviewed by | Ruth Castellanos, chief engineer, as board chair, with Marcus Oyelaran, ISSM |
| Recorded by the board | CCB-2027-212, on 2030-08-27 |

## How the Batch Was Chosen

The flight safety and keys tier closed its confirmations in July, so the teams moved to the mission data tier on 2030-08-05. They took the conditions in rank order, as POAM-2030-006 sets. Three kinds were passed over. First, a condition that waits on an outside party, such as the CSSP, DISA, Microsoft, or a supplier, waits for that party. Second, a condition another POA&M item already dates, such as those due 2030-09-30, keeps that item's date. Third, a condition the July decision log review re-dated keeps its new date.

## The 40 Conditions

| No. | From | Condition | Owner | Confirmed | Result |
|---|---|---|---|---|---|
| 1 | CCB-2027-045 | Confirm the running GitLab version is 18.10 or later, so a guard failure stops every later stage | Platform Team | 2030-08-05 | Confirmed on the live system as the condition states |
| 2 | CCB-2027-076 | Confirm the tiering job's ticket updates, and that ACAS findings reach the service desk carrying admin-tier0 | Security Team | 2030-08-05 | Confirmed on the live system as the condition states |
| 3 | CCB-2027-079 | Move the hub's and spokes' privileged role eligibility and Tier 0 key administrator grants into the management root, so the landing zone pipeline can apply the hub and spokes | Platform Team, with the Tier 0 administrators | 2030-08-06 | Built, then confirmed on the live system as the condition states |
| 4 | CCB-2027-082 | Confirm with the pilot workstation that co-management enrolls it and reports compliance, before the other workstations move | Platform Team | 2030-08-06 | Confirmed on the live system as the condition states |
| 5 | CCB-2027-085 | Confirm Key Vault's endpoint member name, and that each vault's public endpoint refuses connections from outside KESTREL | Platform Team | 2030-08-07 | Confirmed on the live system as the condition states |
| 6 | CCB-2027-087 | Create each server's two application roles and the rotator's Entra principal, and confirm each application starts cleanly on its second role | Platform Team, with the Tier 0 administrators | 2030-08-07 | Built, then confirmed on the live system as the condition states |
| 7 | CCB-2027-090 | Confirm on the live pipeline that runner settings block install scripts, that a planted sample is quarantined and alerts, and that a planted Critical IaC finding holds a merge request | Platform Team | 2030-08-08 | Confirmed on the live system as the condition states |
| 8 | CCB-2027-091 | Create and vault the three GitLab tokens, delete the guard's old CI/CD variable, give Graph admin consent, and confirm each person's tier accounts share an employeeId | Platform Team, with the Tier 0 administrators | 2030-08-08 | Built, then confirmed on the live system as the condition states |
| 9 | CCB-2027-093 | Confirm Veeam's roles, MFA, FIPS mode, and per-job keys, and KeyControl's retired key retention, on the live backup server | Platform Team, with the Tier 0 administrators | 2030-08-09 | Confirmed on the live system as the condition states |
| 10 | CCB-2027-093 | Move the EDR responders to a Defender role without the tamper protection permission | Security Team | 2030-08-09 | Built, then confirmed on the live system as the condition states |
| 11 | CCB-2027-096 | Confirm on the first application pipeline that GitLab SAST reports the coding standard rules as High, and that the hardening gate holds signing on a planted root image | Platform Team, with the PMO ISSE | 2030-08-12 | Confirmed on the live system as the condition states |
| 12 | CCB-2027-097 | Confirm the Threat Prevention subscription on the VM-Series and set the PAN-OS management settings the template cannot hold | Platform Team | 2030-08-12 | Confirmed on the live system as the condition states |
| 13 | CCB-2027-098 | Confirm the CNSA crypto policy, the three SCAP rule IDs, and the SFTP log format on a RHEL host, and that CyberArk holds an SSH key for every brokered account | Platform Team, with the Tier 0 administrators | 2030-08-13 | Confirmed on the live system as the condition states |
| 14 | CCB-2027-099 | Confirm NFS encryption in transit and Confluence's session limits, which acceptances ACC-2028-001 and ACC-2028-002 rely on | Platform Team | 2030-08-13 | Confirmed on the live system as the condition states |
| 15 | CCB-2027-100 | Confirm Entra Connect app-based authentication at version 2.6.84.0 or later, and that the sync rule carries the CAC bindings | Platform Team (Tier 0 administrators) | 2030-08-14 | Confirmed on the live system as the condition states |
| 16 | CCB-2027-101 | Confirm the GitLab Ultimate features secret scanning relies on, the push protection audit event names, and CyberArk PKI logon and CCP for automation | Platform Team, with the Security Team | 2030-08-14 | Confirmed on the live system as the condition states |
| 17 | CCB-2027-101 | Build the Windows baseline setting that denies interactive sign-in to the service account group | Platform Team | 2030-08-15 | Built, then confirmed on the live system as the condition states |
| 18 | CCB-2027-102 | Confirm the Panorama App-ID names, DRS 2.1 in US Gov Virginia, and each application's allowed methods and admin paths | Platform Team, with the Security Team | 2030-08-15 | Confirmed on the live system as the condition states |
| 19 | CCB-2027-109 | Confirm the PDC peer flag, that STIG remediation keeps chrony's servers, and the SyncServer settings | Platform Team | 2030-08-16 | Confirmed on the live system as the condition states |
| 20 | CCB-2027-110 | Build the network path for the personnel feeds, and confirm each signing certificate and the first extract | Platform Team, with IT Operations | 2030-08-16 | Built, then confirmed on the live system as the condition states |
| 21 | CCB-2027-112 | Build the catalog host, its scan credentials, and its evidence reader grant, and run the first report-only pass | Data Team, with the Platform Team | 2030-08-19 | Built, then confirmed on the live system as the condition states |
| 22 | CCB-2027-112 | Confirm the Veeam object lock settings and each copy's lock mode, and record the first quarterly lock proof | Platform Team | 2030-08-19 | Confirmed on the live system as the condition states |
| 23 | CCB-2027-116 | Confirm the internet path policy alias and compliance scan, the WVD zone names, host pool private access, and the AVD agent from Artifactory | Platform Team | 2030-08-20 | Confirmed on the live system as the condition states |
| 24 | CCB-2027-116 | Confirm the JIT request type and automation grant, the proxy and RDP idle limits, and CyberArk's key rotation | Platform Team | 2030-08-20 | Confirmed on the live system as the condition states |
| 25 | CCB-2027-117 | Confirm the forwarder's Windows account, the Defender event fields and health report, and the audit rule keys on the first hosts | Platform Team, with the Security Team | 2030-08-21 | Confirmed on the live system as the condition states |
| 26 | CCB-2027-120 | Run the remote session disconnect exercise's logoff and drain steps on a host pool | Platform Team, with the Security Team | 2030-08-21 | Confirmed on the live system as the condition states |
| 27 | CCB-2027-126 | Confirm the catalog reads column classifications, and the portal queries on randomized columns with the key loaded from a privileged access workstation | Data Team, with Mission Team 1 and the Platform Team | 2030-08-22 | Confirmed on the live system as the condition states |
| 28 | CCB-2027-126 | Compare the live NSG rules with nsg-rules.yaml and the tag value policy compliance results | Platform Team | 2030-08-22 | Confirmed on the live system as the condition states |
| 29 | CCB-2027-127 | Confirm the PAN-OS decryption actions, the Panorama prior-state attributes, and the pan:traffic fields, and apply the decryption policy | Platform Team, with the Security Team | 2030-08-23 | Confirmed on the live system as the condition states |
| 30 | CCB-2027-127 | Hold the forward trust key ceremony, and apply the quarantine group, its policy, and the four tenant settings from a privileged access workstation | Platform Team (Tier 0 administrators) | 2030-08-23 | Built, then confirmed on the live system as the condition states |
| 31 | CCB-2027-128 | Confirm VPMP tiering reads training findings, the AML job write operation, the cosign attestation, and the training run identity in the logs | ML Team, with the Security Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 32 | CCB-2027-129 | Confirm the APIC export location, the Configuration Manager backup task, the AAP dump reaching Splunk, and the SFTP chroot on the backup server | Platform Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 33 | CCB-2027-131 | Exempt the two Istio system namespaces from the allowed registry constraint | Platform Team | 2030-08-26 | Built, then confirmed on the live system as the condition states |
| 34 | CCB-2027-133 | Confirm the RPZ order, the API Management fingerprint header, the SPAN sessions, the dangling record tickets, and the Defender plans in each spoke | Platform Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 35 | CCB-2027-135 | Confirm the training job environment, the MLflow tags and metrics, the job download layout, the run creator fields, and the snapshot provenance lookup | ML Team, with the Platform Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 36 | CCB-2027-135 | Confirm the Artifactory allow-list and PyPI exclude pattern used to suspend a catalog component, and let the AI-BOM generator accept a model trained from scratch | Platform Team, with the ML Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 37 | CCB-2027-136 | Confirm the Veeam health check cmdlets and event text, the four-eyes role and its events, and that the first monthly check fits its window | Platform Team, with the Security Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 38 | CCB-2027-136 | Confirm the guard's release rules, filters, dirty word list, and log feed, and the first inspection records in Splunk | Security Team, with the Platform Team | 2030-08-26 | Confirmed on the live system as the condition states |
| 39 | CCB-2027-137 | Confirm the alert index retention, the notable event and SOAR fields, and the sign-in and logon fields the tiering detections read | Security Team, with the Platform Team (Tier 0 administrators) | 2030-08-26 | Confirmed on the live system as the condition states |
| 40 | CCB-2027-137 | Confirm the pipeline job names the jobs API returns and the blob metadata the evidence collector writes | Platform Team | 2030-08-26 | Confirmed on the live system as the condition states |

## Result

All 40 conditions are confirmed and closed in CCB-2027-212. That leaves 125 mission data conditions open under POAM-2030-006, whose first milestone stays due 2030-10-31.

No component carried test traffic with its condition open during the month. The rest of the tier carries on in rank order from September, so the remaining conditions should close before the milestone date.

The confirmations rest on the owning teams' records of each window. The SCA has not examined them.
