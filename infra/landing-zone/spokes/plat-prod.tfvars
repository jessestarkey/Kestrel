# Platform Prod spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000004"
name            = "plat-prod"
address_space   = "10.20.64.0/20"

subnets = {
  aks               = "10.20.64.0/21"
  workloads         = "10.20.72.0/23"
  dns               = "10.20.74.0/28"
  private-endpoints = "10.20.75.0/24"
}

tags = {
  owner-team          = "Platform"
  segment             = "Platform Prod"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-critical"
  recovery-objective  = "4h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}

# The pipeline's release signing key, used by the protected release runner. Generated in the vault's HSMs, P-384 under CNSA, rotated yearly (KMP, Section 3).
generated_keys = {
  release-signing = { type = "EC-HSM", operations = ["sign", "verify"], rotate_days = 365 }
}

# Secrets the vault holds, imported by the Tier 0 administrators rather than generated.
# Dependency-Track reads the first three under its grants in infra/identity/workloads.yaml.
# The GitHub App key and the service desk token are the copies of record for what an
# administrator enters into Dependency-Track's encrypted store. AP-5.12.1. Confluence
# reads its own three under its grants, AP-1.4. infra/identity/secrets.yaml lists each
# secret's owner, cadence, and rotation, ID-3.6.
held_secrets = {
  dtrack-db-username          = "The database role Dependency-Track signs in as, one of a pair the secret rotator alternates"
  dtrack-db-password          = "That role's password, rotated every 30 days by the secret rotator"
  dtrack-kek                  = "The Tink keyset that encrypts Dependency-Track's stored secrets"
  dtrack-github-app-key       = "The program GitHub App's private key, in PKCS#8, for GitHub Security Advisories"
  dtrack-jira-token           = "The service desk account's personal access token, for opening tickets"
  vpmp-tiering-jira-token     = "The VPMP tiering job account token, which sets tiers and due dates on vulnerability tickets"
  exposure-intake-jira-token  = "The exposure intake job account token, which opens and escalates exposure tickets"
  exposure-asm-token          = "The read-only API key the exposure intake job reads Tenable Attack Surface Management's inventory with"
  exposure-gitguardian-token  = "The read-only API token the exposure intake job reads GitGuardian's public monitoring incidents with"
  jira-assets-release         = "The inventory account token the release runner uses to mark an application fielded in Assets"
  contrast-audit-token        = "The TeamServer read-only audit user's API key, Authorization value, and organization ID, which the RASP coverage report reads"
  contrast-stage-token        = "The TeamServer read-only stage user's API key, Authorization value, and organization ID, which the mission teams' IAST results jobs read"
  assets-resource-graph-token = "The discovery account token that writes Azure Resource Graph results into the KESTREL Inventory schema"
  assets-defender-token       = "The discovery account token that writes the Defender for Endpoint device inventory into the KESTREL Inventory schema"
  assets-apic-token           = "The discovery account token that writes data center fabric endpoints into the KESTREL Inventory schema"
  gitlab-guard-token          = "The read_api group access token the pipeline integrity guard, the SIA intake, and the release gate read the GitLab API with"
  gitlab-governance-token     = "The read_api group access token, at the Maintainer role, the daily branch protection scan and CI variable audit read settings with"
  gitlab-drift-ticket-token   = "The api group access token, at the Reporter role, the branch protection scan opens and closes drift issues with"
  jira-secret-sweep-token     = "The secret exposure sweep account's read-only token, which reads service desk tickets"
  wiki-secret-sweep-token     = "The secret exposure sweep account's read-only token, which reads Confluence pages"
  splunk-stage-probe-token    = "The read-only search token the stage conformance probe reads the release's security events in Splunk with"
  splunk-detection-token      = "The token the detection pipeline reads live rule versions, backtests, and promotes detection rules in Splunk with"
  net-state-panorama          = "The Panorama root's OpenTofu state passphrase, which only the release runner reads, for the drift scan"
  net-state-aci               = "The ACI root's OpenTofu state passphrase, which only the release runner reads, for the drift scan"
  panorama-drift-api-key      = "The API key of Panorama's read-only drift scan administrator, which reads configuration and commits nothing"
  apic-drift-private-key      = "The private key of the APIC's read-only drift scan user, whose certificate the APIC holds"
  tofu-state-agent-tools      = "The agent-tools root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-ai-gateway       = "The ai-gateway root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-content-filters  = "The content-filters root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-databases        = "The databases root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-edge             = "The edge root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-file-shares      = "The file-shares root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-logging          = "The logging root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-private-dns      = "The private-dns root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-recovery-keys    = "The recovery-keys root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  tofu-state-vdi-images       = "The vdi-images root's OpenTofu state passphrase, which only the landing zone pipeline reads"
  mt2-tool-pull-token         = "The read-only Artifactory token the agent tool container groups pull their images with, which the agent-tools root reads"
  psql-admin-dtrack           = "The database server's administrator password, which the databases root reads"
  psql-admin-confluence       = "Confluence's database server administrator password, which the databases root reads"
  confluence-db-username      = "The database role Confluence signs in as, one of a pair the secret rotator alternates"
  confluence-db-password      = "That role's password, rotated every 30 days by the secret rotator"
  confluence-license          = "Confluence Data Center's license key"
  confluence-publisher-token  = "The plan publisher account's Confluence personal access token, replaced before its 90 days run out"
  splunk-hec-backup-token     = "The HTTP Event Collector token the shared home backup job posts its run summaries with, limited to the backup index"
  splunk-hec-findings-token   = "The HTTP Event Collector token the findings run posts its ranked findings with, limited to the app index"
}

# Workload grants on this vault come from infra/identity/workloads.yaml.

# Dedicated hosts, since IL5 requires them for every virtual machine in the US Gov
# regions. One regional group spreads its hosts over two fault domains, and every
# node pool below runs on it. DI-3.2.2 and DI-3.2.4.
host_groups = {
  nodes = { fault_domains = 2 }
}

hosts = {
  nodes-1 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 0 }
  nodes-2 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 1 }
}

# The owning team's PIM-eligible cluster administration group.
cluster_admin_group_object_id = "00000000-0000-0000-0000-000000000111"

# Each cluster's etcd key is imported from the nShield HSMs, and KMS needs its current
# version. Stage and the dev/test clusters take node images a day before prod.
clusters = {
  prod = {
    system_pool = { vm_size = "Standard_D4s_v5", node_count = 2 }
    # The runners pool takes the pipeline's job pods, which select it by its label.
    user_pools = {
      apps    = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 6 }
      runners = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 10 }
    }
    etcd_key_version = "00000000000000000000000000000000"
    maintenance_day  = "Sunday"
  }
}

# The mesh CA, an intermediate under the program root whose key is held here as istiod's
# plug-in CA (KMP Section 4). The Tier 0 administrators import its four secrets.
mesh_ca = {
  root  = "mesh-root-cert"
  chain = "mesh-cert-chain"
  cert  = "mesh-ca-cert"
  key   = "mesh-ca-key"
}
