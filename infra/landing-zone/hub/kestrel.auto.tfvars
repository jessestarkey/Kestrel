# The cloud hub. IDs are notional placeholders, and addresses come from the notional
# plan 10.20.0.0/16. The spokes' values must match their files in ../spokes, which the
# hub's tests check.
subscription_id = "00000000-0000-0000-0000-000000000100"
address_space   = "10.20.0.0/22"
firewall_ip     = "10.20.0.4"

subnets = {
  trust         = "10.20.0.0/26"
  untrust       = "10.20.0.64/26"
  management    = "10.20.0.128/26"
  GatewaySubnet = "10.20.1.0/27"
}

firewall_size    = "Standard_D16s_v5"
vmseries_version = "11.1.4"
dns_servers      = ["10.20.74.4", "10.20.74.5"]

# The break-glass public key and the bootstrap settings come from the pipeline.

spokes = {
  dmz          = { subscription_id = "00000000-0000-0000-0000-000000000001", address_space = "10.20.16.0/20" }
  vdi          = { subscription_id = "00000000-0000-0000-0000-000000000002", address_space = "10.20.32.0/20" }
  plat-devtest = { subscription_id = "00000000-0000-0000-0000-000000000003", address_space = "10.20.48.0/20" }
  plat-prod    = { subscription_id = "00000000-0000-0000-0000-000000000004", address_space = "10.20.64.0/20" }
  ml-devtest   = { subscription_id = "00000000-0000-0000-0000-000000000005", address_space = "10.20.80.0/20" }
  ml-prod      = { subscription_id = "00000000-0000-0000-0000-000000000006", address_space = "10.20.96.0/20" }
  mt1-devtest  = { subscription_id = "00000000-0000-0000-0000-000000000007", address_space = "10.20.112.0/20" }
  mt1-prod     = { subscription_id = "00000000-0000-0000-0000-000000000008", address_space = "10.20.128.0/20" }
  mt2-devtest  = { subscription_id = "00000000-0000-0000-0000-000000000009", address_space = "10.20.144.0/20" }
  mt2-prod     = { subscription_id = "00000000-0000-0000-0000-000000000010", address_space = "10.20.160.0/20" }
  # The recovery key network in US Gov Arizona, peered globally. DA-3.5.1.
  recovery-keys = { subscription_id = "00000000-0000-0000-0000-000000000004", address_space = "10.20.176.0/24" }
}

tags = {
  owner-team          = "Platform"
  segment             = "Cloud hub"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-critical"
  recovery-objective  = "4h"
  exposure            = "public"
  end-of-support      = "service-managed"
}

# The hub's vault and recovery vault, which hold the firewall disk key. DA-2.4.1.
tenant_id                           = "00000000-0000-0000-0000-000000000000"
tier0_admin_group_object_id         = "00000000-0000-0000-0000-000000000099"
vault_private_dns_zone_id           = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.usgovcloudapi.net"
log_analytics_workspace_id          = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
vault_private_endpoint_subnet_id    = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod/subnets/private-endpoints"
recovery_private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/virtualNetworks/vnet-recovery-keys/subnets/private-endpoints"

# The hub's VNet flow log, from the logging root. DE-2.7.1.
flow_log = {
  storage_account_id    = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.Storage/storageAccounts/stkestrelflowlogsva"
  workspace_id          = "00000000-0000-0000-0000-000000000600"
  workspace_region      = "usgovvirginia"
  workspace_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
}

# Defender for Cloud's security contact, from infra/response/contacts.yaml. RS-1.4.1.
security_contact = {
  emails = ["kestrel-security-team@kestrel.mil", "cssp-operations-center@cssp.kestrel.mil"]
  phone  = "+1-555-0142"
}
