# The program evidence repository, in Platform Prod. IDs are notional placeholders.
subscription_id            = "00000000-0000-0000-0000-000000000004"
private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod/subnets/private-endpoints"
blob_private_dns_zone_id   = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.usgovcloudapi.net"
key_vault_id               = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-plat-prod"
key_vault_uri              = "https://kv-kestrel-plat-prod.vault.usgovcloudapi.net/"

# Three years, the floor in infra/policy/evidence-retention.yaml.
immutability_period_in_days = 1095

access = {
  "Security Team adds and reads evidence" = { group_object_id = "00000000-0000-0000-0000-00000000a030", role = "append" }
  "SCA reads evidence"                    = { group_object_id = "00000000-0000-0000-0000-00000000a031", role = "read" }
}

# The evidence filing job's runner, as in spokes/common.tfvars.
workload_principal_ids = {
  runner-platform = "00000000-0000-0000-0000-000000000211"
  runner-release  = "00000000-0000-0000-0000-000000000216"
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
