# KESTREL's NFS file shares, in Platform Prod. IDs are notional placeholders.
subscription_id            = "00000000-0000-0000-0000-000000000004"
private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod/subnets/private-endpoints"
file_private_dns_zone_id   = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.file.core.usgovcloudapi.net"
key_vault_id               = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-plat-prod"
key_vault_uri              = "https://kv-kestrel-plat-prod.vault.usgovcloudapi.net/"
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"

# Confluence Data Center keeps attachments, shared caches, and its cluster state in its
# shared home, which every node mounts read-write.
shares = {
  confluence = {
    account_name = "stkestrelconfhomeva"
    share_name   = "shared-home"
    quota_gb     = 512
    key_name     = "confluence-home"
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
