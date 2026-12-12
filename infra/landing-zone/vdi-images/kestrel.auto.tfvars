# The VDI image gallery, in the VDI spoke's subscription. IDs are notional placeholders.
subscription_id = "00000000-0000-0000-0000-000000000002"
key_vault_id    = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-vdi"
key_vault_uri   = "https://kv-kestrel-vdi.vault.usgovcloudapi.net/"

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
