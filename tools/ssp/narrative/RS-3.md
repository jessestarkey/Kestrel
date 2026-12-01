Containment, eradication, and recovery will follow the IRP, with automation where it is safe and people in the loop where it is not. Splunk SOAR runs the response playbooks and updates the incident's Jira Service Management record at each step. Its service identity can take only the actions the playbooks list. The CSSP runs the containment playbooks from its host pool, and each run pages the Security Team.

Containment uses the tools that already enforce each boundary. Entra ID and Defender XDR disable accounts and revoke sessions automatically from Phase 2. Network isolation is done by hand in Phase 2 and automated in Phase 3. Panorama moves a cloud workload into a quarantine policy, and ACI moves a data center host into a quarantine endpoint group.

The Security Team approves before a playbook touches production. The exception is a CSSP run when an incident cannot wait. No playbook touches fleet systems or the operating sites' admission control.

Containment on the fleet is always manual, run by Fleet Operations under the IRP's fleet section. Nothing is contained on an aircraft while it is airborne, and the operations lead approves each action. Cutting a site's conduit also has a time limit, so a site is never isolated longer than its operations can bear.

Once a threat is contained, owning teams eradicate it at the ISSM's direction, rotating every credential it touched through Key Vault and CyberArk. Fleet Operations eradicates only in a maintenance window or after landing. Artifactory blocks a withdrawn model version from being served again. A compromised signing key is revoked and every package signed with it is re-signed, and a lost aircraft's datalink keys are superseded across the fleet.

A spill of classified information onto KESTREL is handled as its own kind of incident. The ISSM traces every copy, using OpenMetadata and Splunk. Owning teams sanitize their copies, and a copy caught in a locked backup is sanitized by destroying that backup set's key. Affected copies stay held until the PSO and the AO release them, and the spill is reported to the authorities the IRP names.

Recovery restores only from sources older than the attack. Owning teams use Veeam copies and Artifactory versions older than the earliest confirmed attacker activity, and the Security Team checks each source for the incident's indicators first. If no clean source exists, systems are rebuilt from OpenTofu and the Packer golden images. Splunk then watches the recovered system closely for 30 days.

Every incident of severity 2 or higher ends with a lessons-learned review in Confluence. Each finding becomes a Jira item with an owner, tracked until it closes, and design findings go to the PMO ISSE.

Nevertheless, the fleet rules leave a window in which a compromise cannot be contained. No containment action may touch a station, its launch equipment, or its datalink while an aircraft under its control is airborne. Until the aircraft is recovered, the controls in place are the operator, the station's alerts, and the authenticated command link, which accepts commands only from a KESTREL station. The IRP's manual containment runbook covers recovering airborne aircraft safely before a station is isolated.
