Detection depends on logs, so every KESTREL component will send its security events to Splunk. Logging is turned on when a resource is created, and a check flags any source that goes quiet.

Infrastructure and identity come first, from Phase 1. Azure Monitor diagnostic settings send every subscription's and the tenant's activity logs to Splunk over the circuits. On premises, Splunk forwarders collect logs from the directory, the SDN controller, the hypervisors, the server controllers, and CyberArk. Splunk universal forwarders and Defender for Endpoint also collect host logs from every server, privileged access workstation, and VDI desktop in every location. Azure Policy and a Splunk source check flag any source that is missing its logging.

Data services and containers are covered as the pipeline creates them. Data-plane logging is enabled on every cloud database, storage service, Key Vault, and queue, and Azure Policy flags any that lose it. StorageGRID audit logs cover every data lake zone.

AKS audit logs, Defender for Containers runtime events, and Artifactory registry events go to Splunk as well. The landing zone modules enable them when a cluster is created, and Azure Policy flags any that lose them. Azure Machine Learning sends its compute logs through its own diagnostic settings. Splunk's own audit events are forwarded to the CSSP, so activity in the logging platform is visible outside it too.

Applications log what only they can see. From Phase 2, a shared logging library in each team's code sends authorization, data access, and release events to Splunk. API Management logs every request, each model endpoint logs its callers and quota decisions, and the feedback endpoints log every message they accept. COTS output is normalized at ingest. The agents arrive in Phase 3, and their actions are logged from the start. Semantic Kernel logs each of the mission-planning agent's tool calls with its parameters and approval, and the coding agent's OpenHands event stream goes to Splunk as well.

At the edge, Application Gateway WAF logs, and API Management's rate-limit and schema rejection events, go to Splunk. There they are correlated per source and per partner, so a probing campaign stands out even when each request is blocked.

The network is logged end to end. Flow logs from every network security group, ACI flow telemetry, and every Palo Alto firewall's logs go to Splunk, the alternate site's included. Infoblox and Azure DNS query logs cover every resolver. The ground segment's firewalls and resolvers join through the IT/OT DMZ in Phase 3. Splunk stitches each connection together across the circuits, so a flow can be followed from end to end.

The fleet joins last. From Phase 3, the Nozomi sensors at each operating site and the stations' own logs are collected in the IT/OT DMZ and normalized for Splunk. The payload processing workstation's log would be translated as well, but only if the AO re-dates CCSD tailoring action 3 and it connects.
