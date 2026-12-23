> **Notional system.** KESTREL is fictional. This page stands in for the runbooks space in KESTREL's self-hosted Confluence. It is generated from [`infra/response/runbooks.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/runbooks.yaml) and [`threat-protection.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/threat-protection.yaml) by `infra/response/wiki.py`. Edit those files, not this page.

# KESTREL Incident Response Runbooks

These runbooks are the step layer under the [Incident Response Plan](Incident-Response-Plan) (IRP). The IRP says who decides and how fast, and a runbook says what the responder does. Each runbook names the detection that raises it, the team that executes it, and the IRP version it was last reviewed against. Every step names the group a responder activates to perform it, or the action it invokes from the action table below, which carries the command and who may run it. The runbooks are reviewed with the IRP each year and whenever it is revised.

**Handling.** CUI. These runbooks sit in the IRP's restricted space, with the same circulation list.

---

## Cloud Platform Runbooks

*Traces to RS-1.1.1. Each uses the cloud provider's native response actions, and a Defender for Cloud finding selects it by alert type, as the binding below sets out.*

### CR-01: Exposed storage service

**Raised by:** A Defender for Storage or Defender for SQL finding of anonymous access, unusual extraction, or access from an unexpected location

**Executed by:** Security Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Copy the finding's fields, the asset's owner and criticality from Assets, and recent changes onto the incident record (`incident-enrich`, Splunk SOAR, unattended)
2. Set a Defender for Cloud finding in progress, resolved, or dismissed (`dfc-alert-state`, Splunk SOAR, unattended)
3. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)

**Contain.**

1. Close a storage account to every network and to anonymous reads (`storage-network-off`, KESTREL Platform Cloud Administrators)
2. Regenerate both access keys and revoke every user delegation key, which voids every SAS token issued from them (`storage-keys-renew`, KESTREL Platform Cloud Administrators)

**Collect evidence.**

1. Export the store's audit records for the finding's window and the 7 days before it to the evidence store, under IRP Section 4 (KESTREL Security Readers)

**Eradicate.**

1. Remove a role assignment the attacker added or abused (`role-assignment-remove`, KESTREL Tier 0 Identity Administrators)
2. Restore the store's network rules and policy from its OpenTofu, so the code is the known state (KESTREL Platform Cloud Administrators)

**Restore.**

1. Reissue the access the store's consumers need, through their managed identities rather than keys (KESTREL Platform Cloud Administrators)
2. Set a Defender for Cloud finding in progress, resolved, or dismissed (`dfc-alert-state`, Splunk SOAR, unattended)

### CR-02: Stolen workload identity

**Raised by:** An Entra ID Protection risky workload identity, an anomalous service principal sign-in, or a token used from outside the spoke's network

**Executed by:** Security Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Copy the finding's fields, the asset's owner and criticality from Assets, and recent changes onto the incident record (`incident-enrich`, Splunk SOAR, unattended)
2. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)

**Contain.**

1. Suspend a workload or AI agent identity, so it can obtain no new token (`identity-suspend`, Splunk SOAR, after Security Team approval)
2. List and remove a service principal's secrets and certificates (`sp-credential-remove`, KESTREL Tier 0 Identity Administrators)
3. Remove a managed identity's federated credential, so the external workload can no longer sign in as it (`federated-credential-remove`, KESTREL Platform Cloud Administrators)

**Collect evidence.**

1. Export the identity's service principal sign-ins and every control-plane operation it made to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Remove a role assignment the attacker added or abused (`role-assignment-remove`, KESTREL Tier 0 Identity Administrators)
2. Confirm the identity holds only the grants infra/identity/workloads.yaml lists for it (KESTREL Tier 0 Identity Administrators)

**Restore.**

1. Issue a new credential or federation through the pipeline, then re-enable the identity on the incident lead's approval (KESTREL Platform Cloud Administrators)
2. Set a Defender for Cloud finding in progress, resolved, or dismissed (`dfc-alert-state`, Splunk SOAR, unattended)

### CR-03: Compromised subscription or control-plane privilege escalation

**Raised by:** A Defender for Cloud resource manager finding, or a detection of a role assignment or policy change outside the pipeline

**Executed by:** Security Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Copy the finding's fields, the asset's owner and criticality from Assets, and recent changes onto the incident record (`incident-enrich`, Splunk SOAR, unattended)
2. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)
3. List every role assignment, policy exemption, and resource created in the subscription since the finding's window opened (KESTREL Security Readers)

**Contain.**

1. Disable a person's account, or every account of a person found to pose a significant risk (`account-disable`, Splunk SOAR, after Security Team approval)
2. Suspend a workload or AI agent identity, so it can obtain no new token (`identity-suspend`, Splunk SOAR, after Security Team approval)
3. Remove a role assignment the attacker added or abused (`role-assignment-remove`, KESTREL Tier 0 Identity Administrators)

**Collect evidence.**

1. Export the subscription's activity log and the tenant's audit log for the window to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Run the spoke's OpenTofu plan and remove every resource and setting the plan shows the code does not hold (KESTREL Platform Cloud Administrators)

**Restore.**

1. Restore PIM eligibility for the affected groups once their members' credentials are rotated (KESTREL Tier 0 Identity Administrators)
2. Set a Defender for Cloud finding in progress, resolved, or dismissed (`dfc-alert-state`, Splunk SOAR, unattended)

### CR-04: Unauthorized compute workload

**Raised by:** A virtual machine or Kubernetes finding of a crypto miner, a reverse shell, or a workload from an image the release gate did not admit

**Executed by:** Security Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Copy the finding's fields, the asset's owner and criticality from Assets, and recent changes onto the incident record (`incident-enrich`, Splunk SOAR, unattended)
2. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)

**Contain.**

1. Snapshot a virtual machine's disks into the evidence subscription before anything changes (`disk-snapshot`, Splunk SOAR, unattended)
2. Move a cloud workload into a Panorama quarantine policy (`workload-quarantine`, Splunk SOAR, after Security Team approval)
3. Scale a workload in a production cluster to zero and cordon what it ran on (`cluster-workload-stop`, KESTREL Platform Cluster Administrators)

**Collect evidence.**

1. Collect memory and files through Defender XDR live response before the workload is stopped, under IRP Section 4 (KESTREL EDR Responders)

**Eradicate.**

1. Stop and deallocate a virtual machine after its disks are snapshotted (`vm-deallocate`, KESTREL Platform Cloud Administrators)
2. Delete the workload and redeploy what belongs there from its signed image (KESTREL Platform Cloud Administrators)

**Restore.**

1. Return the redeployed workload to its policy once the runtime audit shows it at its certified digest (KESTREL Platform Cloud Administrators)
2. Set a Defender for Cloud finding in progress, resolved, or dismissed (`dfc-alert-state`, Splunk SOAR, unattended)

### CR-05: Key Vault secret exposure or anomalous vault access

**Raised by:** A Defender for Key Vault finding of unusual access, an access policy change, or access from an unexpected identity

**Executed by:** Security Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Copy the finding's fields, the asset's owner and criticality from Assets, and recent changes onto the incident record (`incident-enrich`, Splunk SOAR, unattended)
2. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)

**Contain.**

1. Disable an exposed Key Vault secret while its replacement is issued (`vault-secret-disable`, KESTREL Platform Cloud Administrators)
2. Suspend a workload or AI agent identity, so it can obtain no new token (`identity-suspend`, Splunk SOAR, after Security Team approval)

**Collect evidence.**

1. Export the vault's audit records for the window to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Rotate every secret the identity read, under the KMP's rotation procedure (KESTREL Platform Cloud Administrators)

**Restore.**

1. Re-enable the identity's vault access only for the secrets workloads.yaml grants it (KESTREL Platform Cloud Administrators)
2. Set a Defender for Cloud finding in progress, resolved, or dismissed (`dfc-alert-state`, Splunk SOAR, unattended)

---

## AI/ML Runbooks

*Traces to RS-1.1.3. One runbook covers each AI incident type in IRP Section 2. Containment is a model action, such as a rollback, a withdrawal, or suspending an identity, and triage always starts by finding every deployment of the affected version.*

### AR-01: Training data poisoning

**Raised by:** A snapshot integrity failure in lakeFS, a provenance check failure, or an evaluation regression at certification

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Identify the snapshot and every model version trained on it from the model's lineage in the registry (KESTREL Security Readers)

**Contain.**

1. Mark the model version withdrawn in the model registry, which blocks every new pull and every release that names it (`model-withdraw`, Protected pipeline job)
2. Return the model's traffic to its prior certified version, the rollback the AI/ML Security Plan defines (`model-rollback`, KESTREL ML Cluster Administrators)

**Collect evidence.**

1. Preserve the snapshot and its lakeFS commit history, read-only, as evidence (KESTREL ML Cloud Administrators)

**Eradicate.**

1. Rebuild the training snapshot from the last provenance-verified commit (KESTREL ML Cloud Administrators)

**Restore.**

1. Retrain and recertify before the model returns, under Certification to Field (KESTREL ML Cloud Administrators)

### AR-02: Prompt injection through retrieved reports

**Raised by:** The guardrail's injection finding on a retrieved document, or an output that breaks its system prompt's rules

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Find the retrieved report that carried the instructions and every session that retrieved it (KESTREL Security Readers)

**Contain.**

1. Take a model's serving endpoint out of traffic while keeping it for investigation (`serving-quarantine`, KESTREL ML Cluster Administrators)

**Collect evidence.**

1. Export the sessions' prompts, retrievals, and outputs from the app index to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Remove the report's embeddings from the report index and add its pattern to the guardrail (KESTREL ML Cloud Administrators)

**Restore.**

1. Return the endpoint to traffic once the guardrail rejects the injected report in test (KESTREL ML Cluster Administrators)

### AR-03: Jailbreak abuse

**Raised by:** Abuse monitoring's jailbreak finding on the foundation model or the analyst assistant

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)

**Contain.**

1. Disable a person's account, or every account of a person found to pose a significant risk (`account-disable`, Splunk SOAR, after Security Team approval)

**Collect evidence.**

1. Export the user's sessions and the model's outputs to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Add the technique to the guardrail and the red team suite (KESTREL ML Cloud Administrators)

**Restore.**

1. Confirm the guardrail refuses the technique before the user's access is reviewed (KESTREL ML Cloud Administrators)

### AR-04: Model theft

**Raised by:** A registry download or a serving endpoint extraction pattern outside the model's approved consumers

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window (`activity-review`, KESTREL Security Readers)

**Contain.**

1. Suspend a workload or AI agent identity, so it can obtain no new token (`identity-suspend`, Splunk SOAR, after Security Team approval)
2. Take a model's serving endpoint out of traffic while keeping it for investigation (`serving-quarantine`, KESTREL ML Cluster Administrators)

**Collect evidence.**

1. Export the registry's download records and the endpoint's request logs to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. List and remove a service principal's secrets and certificates (`sp-credential-remove`, KESTREL Tier 0 Identity Administrators)

**Restore.**

1. Return the endpoint with rate limits the investigation sets, and record the stolen version's exposure in the risk register (KESTREL ML Cluster Administrators)

### AR-05: Personal information in model output

**Raised by:** The output filter's personal information finding, or a user report

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Tell the privacy officer within 1 hour, under IRP Section 3 (KESTREL Security Readers)

**Contain.**

1. Take a model's serving endpoint out of traffic while keeping it for investigation (`serving-quarantine`, KESTREL ML Cluster Administrators)

**Collect evidence.**

1. Export the outputs and the source the personal information came from to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Remove the source from the index or the training snapshot it came from (KESTREL ML Cloud Administrators)

**Restore.**

1. Return the model's traffic to its prior certified version, the rollback the AI/ML Security Plan defines (`model-rollback`, KESTREL ML Cluster Administrators)

### AR-06: Adversarial concept drift

**Raised by:** The drift monitor's accuracy or distribution alert on a detection model

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Compare the drifting inputs with the model's certified envelope to tell an adversary from a seasonal change (KESTREL ML Cloud Administrators)

**Contain.**

1. Return the model's traffic to its prior certified version, the rollback the AI/ML Security Plan defines (`model-rollback`, KESTREL ML Cluster Administrators)

**Collect evidence.**

1. Preserve the drifting inputs as an evaluation set (KESTREL ML Cloud Administrators)

**Eradicate.**

1. Retrain on the new signatures through Continuous Training (KESTREL ML Cloud Administrators)

**Restore.**

1. Recertify the retrained version before it replaces the rollback (KESTREL ML Cloud Administrators)

### AR-07: AI agent misuse

**Raised by:** The agent tool-call log showing a call outside the agent's reachable set, a high-risk action without its approval, or a chain of calls it was not granted

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Reconstruct the session from the agent's tool-call and action log (KESTREL Security Readers)

**Contain.**

1. Suspend a workload or AI agent identity, so it can obtain no new token (`identity-suspend`, Splunk SOAR, after Security Team approval)
2. End every open session of an AI agent and hold it to read-only drafting (`agent-sessions-end`, KESTREL ML Cluster Administrators)

**Collect evidence.**

1. Export the tool-call log, the prompts, and the OPA decisions for the session to the evidence store (KESTREL Security Readers)

**Eradicate.**

1. Narrow the agent's reachable set, or find why the approval gate did not fire and fix its policy (KESTREL ML Cloud Administrators)

**Restore.**

1. Re-enable the agent's identity only after its policy passes the red team suite again (KESTREL ML Cloud Administrators)

### AR-08: Tampered or misbehaving onboard edge model

**Raised by:** The aircraft's model hash check at load, or behavior outside the model's certified envelope in flight

**Executed by:** Fleet Operations. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Ground the aircraft at its next landing and read its load record, under the airborne rule in IRP Section 5 (KESTREL Fleet Operations Maintainers)

**Contain.**

1. Load the prior certified onboard model on the affected aircraft on the ground (`edge-model-revert`, KESTREL Fleet Operations Maintainers)
2. Mark the model version withdrawn in the model registry, which blocks every new pull and every release that names it (`model-withdraw`, Protected pipeline job)

**Collect evidence.**

1. Copy the loaded model artifact and the flight's recordings to the evidence store on the ground (KESTREL Fleet Operations Maintainers)

**Eradicate.**

1. Wipe and reload the model storage on every aircraft that carried the version (KESTREL Fleet Operations Maintainers)

**Restore.**

1. Return the aircraft to flight on its prior certified model, with the operations lead's approval (KESTREL Fleet Operations Maintainers)

### AR-09: Foundation model compromise on the provider's side

**Raised by:** The provider's notice of a compromise of the deployment KESTREL uses

**Executed by:** ML Team. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Find every use case that calls the deployment from the AI component catalog (KESTREL Security Readers)

**Contain.**

1. Suspend a workload or AI agent identity, so it can obtain no new token (`identity-suspend`, Splunk SOAR, after Security Team approval)

**Collect evidence.**

1. Export the deployment's request logs for the window the provider names (KESTREL Security Readers)

**Eradicate.**

1. Move the use cases to the version the provider names as fixed, pinned in the catalog (KESTREL ML Cloud Administrators)

**Restore.**

1. Re-test the pinned version under AI/ML Security Plan Section 3 before the identity is re-enabled (KESTREL ML Cloud Administrators)

### AR-10: Lost aircraft

**Raised by:** Fleet Operations declares an aircraft lost

**Executed by:** Fleet Operations. **Reviewed against:** IRP version 1.11.

**Triage.**

1. Find every serving deployment and aircraft load of the affected model version (`registry-lookup`, KESTREL Security Readers)
2. Treat the aircraft's onboard model and datalink module as exposed from the moment it was lost (KESTREL Fleet Operations Maintainers)

**Contain.**

1. Supersede the datalink keys of a lost or tampered aircraft across the whole fleet (`datalink-supersede`, KESTREL Tier 0 Key Custodians)
2. Mark the model version withdrawn in the model registry, which blocks every new pull and every release that names it (`model-withdraw`, Protected pipeline job)

**Collect evidence.**

1. Preserve the last telemetry and the ground station's records of the flight (KESTREL Fleet Operations Maintainers)

**Eradicate.**

1. Revoke the aircraft's device certificates, under the KMP (KESTREL Tier 0 Key Custodians)

**Restore.**

1. Assess with the review board whether the exposed model version must be retrained before the fleet keeps flying it (KESTREL ML Cloud Administrators)

---

## Threat Protection Binding

*Traces to RS-1.1.2.*

Microsoft Defender for Cloud findings reach Splunk through the `platform-alerts` source. A finding that opens or joins an incident is bound to its Jira Service Management record, which carries the fields below. The incident record is the master, so the finding follows it and never closes it.

| Record field | What it carries |
|---|---|
| `defender_alert_id` | The finding's alert name, which the provider's state operations take |
| `defender_alert_type` | The alert type, which selects the runbook |
| `resource_id` | The affected resource's full Azure resource ID |
| `subscription` | The subscription, and so the spoke and its owning team |
| `severity` | The provider's severity, one input to the IRP's severity, never the result |
| `tactics` | The MITRE ATT&CK tactics the provider assigned |

| When | The finding |
|---|---|
| The incident is declared | The finding is set in progress, so the provider's view shows it is being worked |
| The incident closes | The finding is resolved, with the incident ID in the change reference |
| The incident closes as a false positive | The finding is dismissed, and the Security Team tunes the detection under DE-1.1 |
| The provider closes the finding first | Recorded on the incident record, which stays open |

| Alert type | Runbook |
|---|---|
| `Storage.Blob_*` | CR-01 |
| `KV_*` | CR-05 |
| `SQL.*` | CR-01 |
| `*Anomalous*Principal*` | CR-02 |
| `ARM_*` | CR-03 |
| `K8S*` | CR-04 |
| `VM_*` | CR-04 |

---

## Response Actions

A SOAR action runs only under the IRP Section 5 row it names. A manual action is run by a member of the named group, after activating it for the incident.

| Action | Does | How | Runs | Under |
|---|---|---|---|---|
| `dfc-alert-state` | Set a Defender for Cloud finding in progress, resolved, or dismissed | az security alert update --location <region> --name <alert> --status inprogress/resolve/dismiss | Splunk SOAR, unattended | Enrich an alert, open a ticket, or send a notification |
| `incident-enrich` | Copy the finding's fields, the asset's owner and criticality from Assets, and recent changes onto the incident record | The Splunk SOAR enrichment playbook, through the Jira Service Management request API | Splunk SOAR, unattended | Enrich an alert, open a ticket, or send a notification |
| `disk-snapshot` | Snapshot a virtual machine's disks into the evidence subscription before anything changes | az snapshot create, run by the RS-2.3 evidence playbook | Splunk SOAR, unattended | Enrich an alert, open a ticket, or send a notification |
| `evidence-collect` | Capture a host's memory, volatile state, and investigation package into the evidence store, in volatility order | Defender for Endpoint runliveresponse and collectInvestigationPackage, in the order infra/response/collect.py plans | Splunk SOAR, unattended | Collect evidence from a host before containment |
| `aci-quarantine` | Move a data center host into its segment's quarantine endpoint group, which keeps only its logs and its sensor channel | An IP attribute added to the segment's quarantine endpoint group through the APIC REST API | Splunk SOAR, after Security Team approval | Move a data center host into an ACI quarantine endpoint group |
| `aci-release` | Return a data center host from its quarantine endpoint group to its segment | The host's IP attribute removed from the quarantine endpoint group through the APIC REST API | Splunk SOAR, after Security Team approval | Release a quarantined workload or host after the incident lead releases it |
| `workload-release` | Remove a workload or host from the Panorama quarantine group | The quarantine tag unregistered from the address through the XML API | Splunk SOAR, after Security Team approval | Release a quarantined workload or host after the incident lead releases it |
| `indicator-block` | Block an incident's confirmed adversary addresses and domains at the firewalls, in DNS, and on endpoints | A STIX bundle from infra/response/incident_block.py, merged into the indicator feed by the indicator playbook at once | Splunk SOAR, after Security Team approval | Block an incident's adversary addresses and domains through the indicator feed |
| `workload-quarantine` | Move a cloud workload into a Panorama quarantine policy | The Panorama quarantine playbook, tagging the workload's address into the quarantine group | Splunk SOAR, after Security Team approval | Move a cloud workload into a Panorama quarantine policy |
| `account-disable` | Disable a person's account, or every account of a person found to pose a significant risk | The contain-account.yml job template in Ansible Automation Platform, launched by the containment playbook | Splunk SOAR, after Security Team approval | Disable an account in Active Directory and revoke its Entra ID sessions |
| `session-revoke` | Revoke the account's Entra ID sessions and refresh tokens, so every application asks it to sign in again | Microsoft Graph revokeSignInSessions, through the containment playbook | Splunk SOAR, after Security Team approval | Disable an account in Active Directory and revoke its Entra ID sessions |
| `privilege-strip` | Remove the account's eligible and active memberships of every administrative group, so no role is left to activate | Microsoft Graph PIM for Groups schedule requests with action adminRemove, through the containment playbook | Splunk SOAR, after Security Team approval | Remove an account's eligible and active administrative group memberships |
| `account-reinstate` | Re-enable an account the containment disabled, once the incident lead releases it, without restoring any privilege | The contain-account.yml job template in Ansible Automation Platform, in reinstate mode | Splunk SOAR, after Security Team approval | Re-enable a contained account after the incident lead releases it |
| `recovery-watch` | Place a recovered system's hosts and accounts under the 30-day recovery watch with the incident's indicators | The recovery watch playbook, writing recovery_watch events and Enterprise Security local threat intelligence | Splunk SOAR, unattended | Enrich an alert, open a ticket, or send a notification |
| `identity-suspend` | Suspend a workload or AI agent identity, so it can obtain no new token | Disable the service principal, through the containment playbook | Splunk SOAR, after Security Team approval | Suspend a workload or AI agent identity |
| `storage-network-off` | Close a storage account to every network and to anonymous reads | az storage account update --public-network-access Disabled --allow-blob-public-access false | By hand | KESTREL Platform Cloud Administrators |
| `storage-keys-renew` | Regenerate both access keys and revoke every user delegation key, which voids every SAS token issued from them | az storage account keys renew, for each key, then az storage account revoke-delegation-keys | By hand | KESTREL Platform Cloud Administrators |
| `sp-credential-remove` | List and remove a service principal's secrets and certificates | az ad sp credential list --id <app>, then az ad sp credential delete --id <app> --key-id <key> | By hand | KESTREL Tier 0 Identity Administrators |
| `federated-credential-remove` | Remove a managed identity's federated credential, so the external workload can no longer sign in as it | az identity federated-credential delete --identity-name <identity> --name <credential> --resource-group <group> | By hand | KESTREL Platform Cloud Administrators |
| `role-assignment-remove` | Remove a role assignment the attacker added or abused | az role assignment delete --ids <assignment> | By hand | KESTREL Tier 0 Identity Administrators |
| `vm-deallocate` | Stop and deallocate a virtual machine after its disks are snapshotted | az vm deallocate --ids <vm> | By hand | KESTREL Platform Cloud Administrators |
| `vault-secret-disable` | Disable an exposed Key Vault secret while its replacement is issued | az keyvault secret set-attributes --vault-name <vault> --name <secret> --enabled false | By hand | KESTREL Platform Cloud Administrators |
| `activity-review` | Read the activity, sign-in, and resource logs for the identity and the resource across the finding's window | Splunk Enterprise Security, over the azure and alerts indexes | By hand | KESTREL Security Readers |
| `cluster-workload-stop` | Scale a workload in a production cluster to zero and cordon what it ran on | kubectl scale --replicas=0 and kubectl cordon, under the cluster's administrator role | By hand | KESTREL Platform Cluster Administrators |
| `registry-lookup` | Find every serving deployment and aircraft load of the affected model version | The Assets records' observed_version and observed_environment, which the runtime audit writes daily (AP-5.5.1), and the fleet's load records for onboard models | By hand | KESTREL Security Readers |
| `serving-quarantine` | Take a model's serving endpoint out of traffic while keeping it for investigation | kubectl scale --replicas=0 on the endpoint's deployment in ML Prod, leaving its image and logs in place | By hand | KESTREL ML Cluster Administrators |
| `model-withdraw` | Mark the model version withdrawn in the model registry, which blocks every new pull and every release that names it | A protected job in the model's release project clears the version's kestrel.certified property in Artifactory, which the release gate requires, on the ML lead's approval | Protected pipeline job | The release project |
| `model-rollback` | Return the model's traffic to its prior certified version, the rollback the AI/ML Security Plan defines | tools/ai/rollback.py's weight change to the warm side of the model's blue-green pair in ML Prod, refused for a withdrawn version, with no pipeline run (AI-8.14.1) | By hand | KESTREL ML Cluster Administrators |
| `agent-sessions-end` | End every open session of an AI agent and hold it to read-only drafting | Restart the agent's deployment with its tool permissions set to read-only in its OPA bundle | By hand | KESTREL ML Cluster Administrators |
| `edge-model-revert` | Load the prior certified onboard model on the affected aircraft on the ground | Fleet Operations' maintenance load procedure, on the ground only, under IRP Section 5 | By hand | KESTREL Fleet Operations Maintainers |
| `datalink-supersede` | Supersede the datalink keys of a lost or tampered aircraft across the whole fleet | The KMP's datalink key supersession, run by the key custodians from the HSMs | By hand | KESTREL Tier 0 Key Custodians |
