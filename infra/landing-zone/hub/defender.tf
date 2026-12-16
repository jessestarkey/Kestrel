# Defender for Key Vault watches the hub subscription's vaults, and continuous export
# writes its alerts to the security workspace, as in every spoke. DA-3.12.2, under KMP
# Section 5. See the spoke root's defender.tf for the reasoning.

resource "azurerm_security_center_subscription_pricing" "key_vaults" {
  tier          = "Standard"
  resource_type = "KeyVaults"
  subplan       = "PerKeyVault"
}

resource "azurerm_security_center_automation" "export" {
  name                = "ExportToWorkspace"
  location            = var.location
  resource_group_name = azurerm_resource_group.hub.name
  scopes              = ["/subscriptions/${var.subscription_id}"]
  tags                = var.tags

  action {
    type        = "loganalytics"
    resource_id = var.log_analytics_workspace_id
  }

  source {
    event_source = "Alerts"
  }
}
