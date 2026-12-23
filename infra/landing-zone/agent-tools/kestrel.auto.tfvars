# The mission-planning agent's tool sandboxes in Mission Team 2 Prod. IDs are notional
# placeholders. The pull token and the state passphrase come from the pipeline.
subscription_id       = "00000000-0000-0000-0000-000000000010"
agent_tools_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000010/resourceGroups/rg-mt2-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-mt2-prod/subnets/agent-tools"
key_vault_id          = "/subscriptions/00000000-0000-0000-0000-000000000010/resourceGroups/rg-mt2-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-mt2-prod"
key_vault_key_id      = "https://kv-kestrel-mt2-prod.vault.usgovcloudapi.net/keys/cmk-data/00000000000000000000000000000001"
registry_username     = "svc-mt2-tool-pull"
tool_release          = "1.0.0"
binding_key_version   = "notional-version-1"

tags = {
  owner-team          = "Mission Team 2"
  segment             = "Mission Team 2 Prod"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-essential"
  recovery-objective  = "24h"
  exposure            = "internal"
  end-of-support      = "service-managed"
  payload-vendor      = "Payload Vendor B"
}
