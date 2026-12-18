# Defender for Key Vault watches this subscription's vaults for unusual access, and
# continuous export writes its alerts to the security workspace, where Splunk queries
# them. DA-3.12.2, under KMP Section 5.
#
# Microsoft lists Defender for Key Vault and continuous export as generally available in
# Azure Government. The export goes to the workspace rather than through Defender XDR,
# whose integration with a DoD tenant Microsoft does not confirm (CCB-2027-075).

resource "azurerm_security_center_subscription_pricing" "key_vaults" {
  tier          = "Standard"
  resource_type = "KeyVaults"
  subplan       = "PerKeyVault"
}

# Threat detection for the subscription's data services. DA-1.4.1, under DMP Section 2.
# Defender for Storage watches each storage account, Defender for SQL each Azure SQL
# database, and Defender for open-source relational databases each PostgreSQL flexible
# server. Each plan bills only for the resources a subscription holds, so every spoke
# enables all three and a new store is watched from its first write. Microsoft lists
# each plan as generally available in Azure Government. Its sensitive data threat
# detection is not, so the storage plan runs without that extension. Their alerts leave
# through the same continuous export as Key Vault's.
resource "azurerm_security_center_subscription_pricing" "data_services" {
  for_each      = toset(["StorageAccounts", "SqlServers", "OpenSourceRelationalDatabases"])
  tier          = "Standard"
  resource_type = each.key
  subplan       = each.key == "StorageAccounts" ? "DefenderForStorageV2" : null
}

# The portal recognizes a workspace export only under this name.
resource "azurerm_security_center_automation" "export" {
  name                = "ExportToWorkspace"
  location            = var.location
  resource_group_name = element(split("/", module.key_vault.vault_id), 4)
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
