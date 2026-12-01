KESTREL will be ready to respond before an incident starts. The Incident Response Plan (IRP) and its runbooks say who acts and how, and the team trains and exercises against them. Notification and reporting paths are set in advance.

The ISSM will lead every incident in Jira Service Management. The CSSP monitors KESTREL around the clock from Phase 1 and triages alerts. It contains what cannot wait, running the pre-approved containment playbooks from its Azure Virtual Desktop host pool. Splunk forwards all telemetry to it, and a stalled feed raises an alert.

The ISSM tracks each CSSP directive to completion in Jira Service Management, and the CSSP's provider advisories reach KESTREL automatically. The Platform Team, IT Operations, the Data Team, and Fleet Operations each act on their own systems at the ISSM's direction. An AI incident also brings in the model's owner.

From Phase 2, the ISSM will maintain KESTREL's incident response runbooks in Confluence, with response steps automated in Splunk SOAR where that is safe. Cloud runbooks use the provider's native response actions. Fleet runbooks are written with Fleet Operations and follow the airborne rule, so no response step acts on an aircraft in flight. AI incidents have runbooks of their own, and a lost aircraft's datalink keys are superseded across the fleet.

The team practices against those runbooks. Responders train on them in the exercise environment each year, including on simulated incidents. From Phase 2, a tabletop exercise runs twice a year, one with an aircraft or ground segment scenario and one with an AI scenario. A functional exercise follows in Phase 3, once the fleet and agents exist. It then runs each year with the real tools, the CSSP, and the Contingency Plan's owners.

Fleet systems join only by simulator or discussion. Each exercise's findings become tracked items, and the IRP is updated from them.

Notification paths are set in advance. Defender for Cloud's security contact on every subscription and on the tenant is the Security Team's monitored address and the CSSP's operations center. The Security Team checks those contacts each quarter. A declared incident pages the on-call analyst through Jira Service Management and notifies the CSSP's operations center. Severe incidents also page the ISSM and the affected team's lead. If the service desk or the circuits are down, Splunk pages directly over F29, with only an incident ID and severity in the message.

Reporting duties are split by audience. The ISSM notifies the AO, and the CSSP reports up the DoD chain. The foreign disclosure officer notifies partner nations, and the privacy officer reports breaches of personal information. The performer reports incidents on its own laptops to DC3. The IRP sets the time limit for each. Sharing incident information with other organizations, such as an ISAC, starts in Phase 3.
