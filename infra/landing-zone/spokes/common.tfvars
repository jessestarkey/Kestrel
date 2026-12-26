# Values every spoke shares: the cloud hub and the shared services in Platform Prod.
# Resource IDs are notional placeholders until the hub is deployed.
hub_vnet_id                = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/virtualNetworks/vnet-hub"
hub_firewall_ip            = "10.20.0.4"
dns_servers                = ["10.20.74.4", "10.20.74.5"]
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
tenant_id                  = "00000000-0000-0000-0000-000000000000"
# From the private-dns root's private_endpoint_zone_ids output.
vault_private_dns_zone_id   = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.usgovcloudapi.net"
tier0_admin_group_object_id = "00000000-0000-0000-0000-000000000099"

# AKS. Every cluster runs this minor version until the Configuration Control Board
# approves the next, and takes patches automatically. DI-3.2.4.
kubernetes_version      = "1.34"
aks_private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.usgovvirginia.azmk8s.io"

# The Istio add-on revision every cluster runs, changed only through a canary upgrade.
# From asm-1-30 the add-on redirects traffic with Istio CNI, which the restricted Pod
# Security Standard needs. To be confirmed against az aks mesh get-revisions in
# usgovvirginia before deployment.
mesh_revision = "asm-1-30"

# The recovery key network in US Gov Arizona, from the recovery-keys root. Each spoke's
# recovery vault puts its private endpoint there. DA-3.5.1.
recovery_private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/virtualNetworks/vnet-recovery-keys/subnets/private-endpoints"

# Every spoke's VNet flow log, from the logging root. DE-2.7.1.
flow_log = {
  storage_account_id    = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.Storage/storageAccounts/stkestrelflowlogsva"
  workspace_id          = "00000000-0000-0000-0000-000000000600"
  workspace_region      = "usgovvirginia"
  workspace_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
}

# Each registered workload identity's principal ID, from Platform Prod's spoke output
# workload_principal_ids, or the edge root's gateway_principal_id, which the pipeline
# writes here. IDs are notional. DA-3.10, AP-2.22, and DA-2.2.2.
workload_principal_ids = {
  runner-platform     = "00000000-0000-0000-0000-000000000211"
  runner-data         = "00000000-0000-0000-0000-000000000212"
  runner-ml           = "00000000-0000-0000-0000-000000000213"
  runner-mt1          = "00000000-0000-0000-0000-000000000214"
  runner-mt2          = "00000000-0000-0000-0000-000000000215"
  runner-release      = "00000000-0000-0000-0000-000000000216"
  edge-gateway        = "00000000-0000-0000-0000-000000000217"
  dependency-track    = "00000000-0000-0000-0000-000000000218"
  confluence          = "00000000-0000-0000-0000-000000000219"
  vpmp-tiering        = "00000000-0000-0000-0000-000000000220"
  runner-landing-zone = "00000000-0000-0000-0000-000000000221"
  confluence-backup   = "00000000-0000-0000-0000-000000000222"
  secret-rotator      = "00000000-0000-0000-0000-000000000223"
  exposure-intake     = "00000000-0000-0000-0000-000000000224"
  jira-backup         = "00000000-0000-0000-0000-000000000225"
  gitlab-backup       = "00000000-0000-0000-0000-000000000226"
  artifactory-backup  = "00000000-0000-0000-0000-000000000227"
}

# Defender for Cloud's security contact, from infra/response/contacts.yaml. RS-1.4.1.
security_contact = {
  emails = ["kestrel-security-team@kestrel.mil", "cssp-operations-center@cssp.kestrel.mil"]
  phone  = "+1-555-0142"
}
