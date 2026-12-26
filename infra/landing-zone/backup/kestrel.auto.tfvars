# The immutable backup store in US Gov Arizona, in Platform Prod's subscription. IDs are
# notional placeholders.
subscription_id                     = "00000000-0000-0000-0000-000000000004"
recovery_private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/virtualNetworks/vnet-recovery-keys/subnets/private-endpoints"
blob_private_dns_zone_id            = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.usgovcloudapi.net"
recovery_key_vault_id               = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dr-keys/providers/Microsoft.KeyVault/vaults/kv-kdr-plat-prod"
recovery_key_vault_uri              = "https://kv-kdr-plat-prod.vault.usgovcloudapi.net/"
veeam_principal_id                  = "00000000-0000-0000-0000-000000000231"

# The backup jobs' identities, as in spokes/common.tfvars.
workload_principal_ids = {
  confluence-backup  = "00000000-0000-0000-0000-000000000222"
  jira-backup        = "00000000-0000-0000-0000-000000000225"
  gitlab-backup      = "00000000-0000-0000-0000-000000000226"
  artifactory-backup = "00000000-0000-0000-0000-000000000227"
}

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
