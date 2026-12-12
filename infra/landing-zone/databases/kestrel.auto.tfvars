# KESTREL's managed PostgreSQL servers, in Platform Prod. IDs are notional placeholders.
subscription_id              = "00000000-0000-0000-0000-000000000004"
tenant_id                    = "00000000-0000-0000-0000-000000000000"
private_endpoint_subnet_id   = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod/subnets/private-endpoints"
postgres_private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.postgres.database.usgovcloudapi.net"
key_vault_id                 = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-plat-prod"
key_vault_uri                = "https://kv-kestrel-plat-prod.vault.usgovcloudapi.net/"
admin_group_object_id        = "00000000-0000-0000-0000-000000000099"
log_analytics_workspace_id   = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"

# Dependency-Track 5 needs PostgreSQL 14 or later and the pg_trgm extension, which it
# creates itself once Azure allows it.
servers = {
  dtrack = {
    version    = "17"
    sku_name   = "GP_Standard_D2ds_v5"
    storage_mb = 65536
    key_name   = "dtrack-db"
    database   = "dtrack"
    extensions = ["PG_TRGM"]
  }

  # Confluence Data Center supports only PostgreSQL 17 on Azure's flexible server, with
  # one primary node. The zone-redundant standby is never readable, so it stays.
  confluence = {
    version    = "17"
    sku_name   = "GP_Standard_D4ds_v5"
    storage_mb = 131072
    key_name   = "confluence-db"
    database   = "confluence"
    extensions = []
  }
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
