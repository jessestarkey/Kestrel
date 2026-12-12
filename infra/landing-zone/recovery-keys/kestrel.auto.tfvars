# The recovery key network in US Gov Arizona, in Platform Prod's subscription. Addresses
# are illustrative, from the notional plan 10.20.0.0/16. The hub's entry for it must
# match these values.
subscription_id            = "00000000-0000-0000-0000-000000000004"
address_space              = "10.20.176.0/24"
private_endpoint_prefix    = "10.20.176.0/25"
dns_servers                = ["10.20.74.4", "10.20.74.5"]
hub_vnet_id                = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/virtualNetworks/vnet-hub"
hub_firewall_ip            = "10.20.0.4"
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"

tags = {
  owner-team          = "Platform"
  segment             = "Recovery keys"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-critical"
  recovery-objective  = "4h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}
