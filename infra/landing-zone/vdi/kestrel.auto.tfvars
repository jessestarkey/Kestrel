# The VDI host pools, in the VDI spoke's subscription. IDs are notional placeholders. The
# build password and registration expiry come from the pipeline.
subscription_id        = "00000000-0000-0000-0000-000000000002"
spoke_vnet_id          = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-network/providers/Microsoft.Network/virtualNetworks/vnet-vdi"
broker_subnet_id       = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-network/providers/Microsoft.Network/virtualNetworks/vnet-dmz/subnets/snet-vdi-brokers"
host_group_id          = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-hosts/providers/Microsoft.Compute/hostGroups/hg-vdi-desktops"
image_id               = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-images/providers/Microsoft.Compute/galleries/gal_kestrel_vdi/images/kestrel-vdi-win11"
disk_encryption_set_id = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-images/providers/Microsoft.Compute/diskEncryptionSets/des-vdi-desktops"
agent_source           = "https://artifactory.plat-prod.az.kestrel.mil/artifactory/avd-agent"

# The security workspace, NE-2.7.6.
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"

private_dns_zone_ids = {
  wvd        = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.wvd.azure.us"
  wvd_global = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink-global.wvd.azure.us"
}

# The groups the Entra root's VDI access packages grant, from its vdi_pool_group_ids
# output. Notional placeholders.
pool_user_group_ids = {
  platform  = "00000000-0000-0000-0000-00000000a051"
  developer = "00000000-0000-0000-0000-00000000a052"
  ml        = "00000000-0000-0000-0000-00000000a053"
  cssp      = "00000000-0000-0000-0000-00000000a054"
  vendor    = "00000000-0000-0000-0000-00000000a055"
}

tags = {
  owner-team          = "Platform"
  segment             = "VDI"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-critical"
  recovery-objective  = "4h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}
