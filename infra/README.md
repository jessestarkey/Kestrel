# KESTREL Infrastructure and Policy as Code

This is the code behind the baselines the Configuration Management Plan and the Key Management Plan describe. KESTREL is notional, so nothing here is deployed. Every file is still real, though, and the [Validate infrastructure](../.github/workflows/validate.yml) workflow checks it on each change.

| Path | What it is | SABER activities |
|---|---|---|
| [`landing-zone/`](landing-zone/) | OpenTofu modules for the policy baseline and each spoke, with a root for the management group and one for spokes. [`spokes/`](landing-zone/spokes/) holds each of the ten spokes' values. | DI-3.1.3, DI-3.1.4 |
| [`policy/azure/`](policy/azure/) | Azure Policy definitions, grouped into the IL5 secure configuration, cryptographic baseline, encryption at rest, and resource logging initiatives, including public network denial for every private-endpoint service. A check confirms every managed service logs to the security workspace, with a test of gaps. | DI-3.1.3, DA-2.4.1, DA-3.1.2, NE-2.1.2, DE-2.2.8, DE-2.3.5 |
| [`policy/opa/`](policy/opa/) | Rego rules Conftest runs against each OpenTofu plan, so a change is stopped before it reaches Azure Policy, with tests. | DI-3.1.4, DA-3.1.2 |
| [`crypto/hsm/`](crypto/hsm/) | The nShield security world as declared settings: Level 3 mode, card quorums, and holders. A check tests it against the KMP's rules, and a test proves broken worlds fail. | DA-3.4.1, DA-3.4.3 |
| [`landing-zone/modules/key-vault/`](landing-zone/modules/key-vault/) | Each spoke's Key Vault Premium: private endpoint only, Entra ID roles, purge protection, every operation logged, a key administrator role that cannot read secrets or use keys, and single-object workload grants. Tests check each property. | DA-3.3.1 |
| [`identity/entra/`](identity/entra/) | OpenTofu for Entra ID's administrative units, one per team plus Tier 0 and outside parties, with account administration scoped to each. Tests prove only the Tier 0 administrators can manage Tier 0. | ID-1.3.2 |
| [`identity/authentication.yaml`](identity/authentication.yaml) | The authentication policy as data: the hardware certificate strengths with their certificate policy OIDs, each population's strength, the assurance levels, the logon limits, the residual passwords, and every place the notice and consent banner appears. The Entra root builds its sign-in policies from it, and a check ties it to AMP Section 2, with a test of broken policies. The `nios_banner` role sets the banner on the Infoblox Grid. | ID-2.1.1, ID-2.1.2, ID-2.1.4, ID-2.1.5, ID-2.1.7, ID-2.1.8 |
| [`identity/workloads.yaml`](identity/workloads.yaml) | The cloud workload identity register. The spoke root builds a managed identity federated to its cluster for each AKS workload. The cluster-wide policy in [`kubernetes/cluster/`](kubernetes/cluster/) lets those pods reach only Entra ID's sign-in host, and the pipeline's sign-in template uses them. A check ties them together, with a test of broken registers. | ID-3.1.1, ID-3.1.3 |
| [`ansible/`](ansible/) | The RHEL 9 STIG role, applied through OpenSCAP with approved deviations as a tailoring file, and the Windows STIG role, applied from DISA's GPO package. The Active Directory OU structure the administrative units mirror, with a test of its names. The `hsm_audit` role forwards the HSMs' audit records to Splunk, and the `bmc_hardening` role brings each server's management controller to its baseline through Redfish, each with a test. The `kvm_storage_encryption` role keeps each KVM host's guest disks on a LUKS2 volume bound to its TPM. | DI-3.1.2, DI-3.2.5, ID-1.3.2, DA-2.4.1, DA-3.4.3 |
| [`crypto/`](crypto/) | The cryptographic module inventory, with the FIPS 140-3 level the KMP requires of each. | DA-3.1.1 |
| [`crypto/keys/`](crypto/keys/) | The customer-managed key register, with a check against the clusters, managed services, and recovery vaults, and the daily key job's decision script and its test. The job is `ansible/rotate-cmk.yml`. The comparison of each resource's at-rest key with the register runs on the Resource Graph export, with a test on a notional sample. | DA-2.4.3, DA-3.5.1 to DA-3.5.3 |
| [`landing-zone/recovery-keys/`](landing-zone/recovery-keys/) | The recovery key network in US Gov Arizona, which holds each spoke's recovery vault's private endpoint, with a test. | DA-3.5.1 |
| [`landing-zone/logging/`](landing-zone/logging/) | The cloud logging path in Platform Prod: the security workspace, its export to an Event Hub for Splunk, and the flow log storage account with its one policy exemption, with tests. [`policy/exemptions.yaml`](policy/exemptions.yaml) registers that exemption, and a check ties it to its board decision. | DE-2.7.1 |
| [`crypto/pki/`](crypto/pki/) | KESTREL's certificate authorities, external trust anchors, and certificate profiles, with a check against KMP Section 4 and a test of broken settings. The `adcs_templates` Ansible role builds the AD CS templates from the same file. | DA-3.7.1, DA-3.7.2 |
| [`landing-zone/private-dns/`](landing-zone/private-dns/) | Azure DNS private zones: the Government private endpoint zones and one internal zone per spoke, each linked only to the resolvers' network, with tests. | NE-3.4.1, NE-3.4.2 |
| [`network/`](network/) | The circuits and BGP sessions, the shared rule base with each allow rule traced to its data flow, the macro segment plan, and the managed service integration register. Each has a check and a test of broken versions. The `panorama` root builds the rule base through Panorama. | NE-1.1.1 to NE-1.1.3, NE-1.4.1 to NE-1.4.4, NE-2.1.4, NE-2.1.5, NE-2.2.1, NE-2.2.2, NE-2.2.4, NE-2.4.6, NE-2.4.7 |
| [`inventory/`](inventory/) | The asset inventory's schema, the Resource Graph discovery queries, a reconciler with a test on sample exports, and the license register, checked against the Security Implementation Plan's catalog. | DI-1.1.1 to DI-1.1.3, DI-1.1.5 |
| [`splunk/`](splunk/) | The security monitoring platform: the indexer cluster and forwarding tiers, the source register for every logging outcome, and the routing of findings, rendered into Splunk apps, with a check and a test of broken setups. `ansible/deploy-splunk.yml` puts each app on its tier, including the forwarders' TLS syslog listeners. `ansible/enable-dns-logging.yml` turns on the Infoblox Grid's query logging. | DE-3.1.1 to DE-3.1.3, DE-2.7.2, DE-2.7.3 |
| [`pipeline/`](pipeline/) | The GitLab runners on Platform Prod's AKS cluster: each team's runner in its own namespace, unprivileged non-root job pods with no inbound access, Artifactory images only, and one protected release runner. Helm values and manifests are rendered from one file, with a check and a test. | AP-2.21.1, AP-2.21.2 |
| [`landing-zone/edge/`](landing-zone/edge/) | The DMZ edge: Application Gateway WAF v2, private only, with one HTTPS listener per application, HTTP only redirected, CNSA TLS, and a rate limit per application, with tests. | NE-2.2.3 |
| [`images/`](images/) | The server golden images, RHEL 9 and Windows Server 2022, built by Packer on premises for the KVM hosts. The VDI image's build script, which hardens a short-lived VM on the dedicated hosts through Run Command. The container base images built on Iron Bank. A check holds every compute baseline together, with a test of broken ones. | DI-3.2.1 to DI-3.2.3 |
| [`landing-zone/modules/dedicated-hosts/`](landing-zone/modules/dedicated-hosts/) | Each subscription's Azure Dedicated Hosts, which every cloud virtual machine and node pool runs on, as IL5 requires in the US Gov regions, with tests. | DI-3.2.2, DI-3.2.4 |
| [`landing-zone/modules/aks/`](landing-zone/modules/aks/) | The AKS baseline every cluster is built from: private, Entra ID only, FIPS nodes on the dedicated hosts, and customer-managed keys for etcd and disks, with tests. Each spoke's clusters are in its values file. | DI-3.2.4 |
| [`landing-zone/vdi-images/`](landing-zone/vdi-images/) | The VDI golden image's gallery and definition, with tests. | DI-3.2.1 |
| [`kubernetes/baseline/`](kubernetes/baseline/) | The namespace baseline, with the restricted Pod Security Standard and deny-all network policies, and the weekly kube-bench job. | DI-3.2.4 |
| [`landing-zone/hub/`](landing-zone/hub/) | The cloud hub, with tests. The VM-Series pair runs on a dedicated host in each of two zones behind an HA ports load balancer. The hub holds its side of every spoke peering, and gateway routes send circuit traffic through the firewalls. | NE-2.4.1 to NE-2.4.4 |

**The landing zone.** The `management` root defines the policies once at the KESTREL management group and assigns both initiatives there, so every spoke inherits them. The `spoke` root then builds one spoke per subscription, run once per spoke:

```
tofu -chdir=landing-zone/spoke plan -var-file=../spokes/common.tfvars -var-file=../spokes/mt1-prod.tfvars
```

Each spoke peers only with the cloud hub, routes everything through the hub firewall, and denies inbound traffic unless a team's mapped flow allows it. OpenTofu encrypts state and plans before they reach the backend. Resource IDs and address ranges are illustrative.

**Checking locally.** With Docker, and from the repository root:

```
python infra/policy/azure/check.py
python infra/crypto/check.py
docker run --rm -v "$PWD/infra/policy/opa:/p" openpolicyagent/opa:1.4.2 test /p
docker run --rm -v "$PWD/infra:/infra" -w /infra/landing-zone/spoke ghcr.io/opentofu/opentofu:1.10.10 init -backend=false
```
