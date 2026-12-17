# Platform Prod's shared DNS. Resource IDs are notional placeholders.
subscription_id  = "00000000-0000-0000-0000-000000000004"
resolver_vnet_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod"

# From Microsoft's "Azure Private Endpoint private DNS zone values", Government section,
# for the services KESTREL uses. Azure OpenAI resolves through the cognitive services
# zone, since Azure Government lists no separate OpenAI zone.
private_endpoint_zones = [
  "privatelink.vaultcore.usgovcloudapi.net",
  "privatelink.blob.core.usgovcloudapi.net",
  "privatelink.file.core.usgovcloudapi.net",
  "privatelink.database.usgovcloudapi.net",
  "privatelink.postgres.database.usgovcloudapi.net",
  "privatelink.azurecr.us",
  "usgovvirginia.privatelink.azurecr.us",
  "usgovarizona.privatelink.azurecr.us",
  "privatelink.cognitiveservices.azure.us",
  "privatelink.api.ml.azure.us",
  "privatelink.notebooks.usgovcloudapi.net",
  "privatelink.search.azure.us",
  "privatelink.usgovvirginia.azmk8s.io",
  "privatelink.usgovarizona.azmk8s.io",
  "privatelink.servicebus.usgovcloudapi.net",
  "privatelink.azure-api.us",
  "privatelink.monitor.azure.us",
  "privatelink.adx.monitor.azure.us",
  "privatelink.oms.opinsights.azure.us",
  "privatelink.ods.opinsights.azure.us",
  "privatelink.agentsvc.azure-automation.us",
  # Azure Virtual Desktop's connection and feed endpoints, and its global discovery
  # endpoint. NE-2.7.1.
  "privatelink.wvd.azure.us",
  "privatelink-global.wvd.azure.us",
]

spokes = ["dmz", "vdi", "plat-devtest", "plat-prod", "ml-devtest", "ml-prod", "mt1-devtest", "mt1-prod", "mt2-devtest", "mt2-prod"]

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
