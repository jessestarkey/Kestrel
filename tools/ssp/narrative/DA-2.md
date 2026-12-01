Every piece of KESTREL's data will be encrypted, in transit and at rest, under keys KESTREL controls. Labels add a further layer, giving each team's or vendor's data its own key.

In transit, every endpoint KESTREL terminates will accept only TLS 1.2 or later, with TLS 1.3 preferred and CNSA cipher suites. That covers Application Gateway, the Istio service mesh, and the Palo Alto firewalls. Service-to-service connections use mutual TLS with program PKI certificates, and user-facing edge services present DoD PKI server certificates. Provider-managed endpoints present the provider's certificates, and Azure Policy enforces their minimum TLS version. On premises, Corelight flags any plaintext connection attempt. Before Phase 1 ends, the inherited control check confirms that the Istio add-on is available in Azure Government.

Files move only over HTTPS or SFTP, including the recordings that cross the ground segment conduit. Administrative SSH and RDP run only through CyberArk or a VDI session, never directly, and every transfer is logged to Splunk. The one possible exception is the payload processing workstation's transfer, and only if its replacement slips and the AO re-dates CCSD tailoring action 3.

At rest, encryption will be on by default for every disk, storage service, database, and backup, and Azure Policy blocks any cloud resource without it. On premises, StorageGRID and Veeam encrypt under keys from the HSMs.

KESTREL owns and controls the keys for every store that holds mission data, models, or backups. Cloud keys are customer-managed in Key Vault Premium, imported from the nShield HSMs, and on-premises stores draw their keys from the HSMs directly. Platform-managed keys are allowed only for synthetic or sanitized dev/test data, and never in ML Dev/Test. The KMP maps each data class to its key tier.

Labels then add separation within a store. From Phase 2, each data lake zone encrypts under its own key on StorageGRID, selected by the record's label. The ingest pipelines supply the key on each request. A workload that escapes the network controls still cannot read another team's or vendor's data.

Azure SQL column encryption protects personal fields in KESTREL-built databases. The service desk database uses transparent encryption under a customer-managed key instead, since column encryption would break its queries. Scans confirm that every labeled record sits under the key its label requires.

Data in use is not encrypted, apart from the personal fields under column encryption, which stay encrypted inside the database engine. No workload needs confidential computing today, and it is the first option to consider if one ever needs mission data protected while in use.
