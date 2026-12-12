When something goes wrong, KESTREL will turn alerts into incidents quickly and investigate them with full context. From Phase 2, correlated Splunk Enterprise Security alerts above the declaration threshold open an incident in Jira Service Management automatically. Each record carries the affected asset's owner, team, mission criticality, and recent changes, pulled from Jira Service Management Assets.

That rating comes from each asset's tags and from the business impact analysis. The command link, the stations, the identity provider, the HSMs and PKI, and the signing and registry path rank highest. Once the business impact analysis completes, its scores feed prioritization directly, from Phase 3.

Severity is then computed from the asset's mission criticality, the data's sensitivity, the incident's scope, and any effect on an aircraft. AI incidents have their own taxonomy, covering poisoning, prompt injection, model theft, agent misuse, and a tampered edge model. Each severity has its own paging route. From Phase 3, a Splunk dashboard tracks the time to triage, contain, and recover.

Analysts investigate in Splunk Enterprise Security and save their queries and findings with the incident's record. Owning teams raise their logging within an hour of a request. On fleet equipment, logging changes go only through the vendor's engineering path, with Fleet Operations' agreement.

Evidence is collected under the IRP from Phase 2. Defender XDR live response collects memory and files under the EDR responder role, and a playbook takes cloud disk snapshots. Evidence goes to a StorageGRID bucket under retention lock that only the Security Team can read, and it is excluded from replication. Automated collection follows in Phase 3, once the playbooks have run by hand.

Analysts examine copies, never originals, on an isolated forensic workstation that cannot reach production. Fleet equipment is imaged only in a maintenance window or after landing. Crypto modules and HSMs are never imaged.

Evidence from the fleet is the exception to this process. Equipment is imaged only in a maintenance window or after landing, so evidence from an aircraft waits until it is on the ground, and anything held only in its memory may be gone by then. Crypto modules and HSMs are never imaged, so their side of an incident is examined through the operations they log to Splunk.
