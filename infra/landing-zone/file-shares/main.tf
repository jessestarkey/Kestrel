# KESTREL's NFS file shares, in Platform Prod. AP-1.4.
#
# Each share sits in its own Azure Files Premium storage account, reached only through a
# private endpoint in Platform Prod's private endpoint subnet, with public access and
# shared keys off. Its data is encrypted under its own customer-managed key from the HSMs,
# which only the account's identity may use (KMP, Section 2). Secure transfer stays
# required, so every NFS mount must use encryption in transit through the AZNFS mount
# helper, and TLS 1.2 is the minimum. Every account sends its logs to the security
# workspace.
#
# Today one share holds Confluence Data Center's shared home. A later service adds its
# own entry to shares, with its own key.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

resource "azurerm_resource_group" "shares" {
  name     = "rg-plat-prod-file-shares"
  location = var.location
  tags     = var.tags
}

# Each account's identity, which may use only that account's key.
resource "azurerm_user_assigned_identity" "account" {
  for_each            = var.shares
  name                = "id-st-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.shares.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "account_key" {
  for_each             = var.shares
  scope                = "${var.key_vault_id}/keys/${each.value.key_name}"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.account[each.key].principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_storage_account" "share" {
  for_each                          = var.shares
  name                              = each.value.account_name
  location                          = var.location
  resource_group_name               = azurerm_resource_group.shares.name
  account_kind                      = "FileStorage"
  account_tier                      = "Premium"
  account_replication_type          = "ZRS"
  https_traffic_only_enabled        = true
  min_tls_version                   = "TLS1_2"
  public_network_access_enabled     = false
  shared_access_key_enabled         = false
  allow_nested_items_to_be_public   = false
  infrastructure_encryption_enabled = true
  tags                              = var.tags

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.account[each.key].id]
  }

  customer_managed_key {
    key_vault_key_id          = "${trimsuffix(var.key_vault_uri, "/")}/keys/${each.value.key_name}"
    user_assigned_identity_id = azurerm_user_assigned_identity.account[each.key].id
  }

  network_rules {
    default_action = "Deny"
    bypass         = ["None"]
  }

  share_properties {
    retention_policy {
      days = 14
    }
  }

  depends_on = [azurerm_role_assignment.account_key]
}

resource "azurerm_storage_share" "this" {
  for_each           = var.shares
  name               = each.value.share_name
  storage_account_id = azurerm_storage_account.share[each.key].id
  enabled_protocol   = "NFS"
  quota              = each.value.quota_gb
}

resource "azurerm_private_endpoint" "share" {
  for_each            = var.shares
  name                = "pe-${each.value.account_name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.shares.name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = each.value.account_name
    private_connection_resource_id = azurerm_storage_account.share[each.key].id
    subresource_names              = ["file"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "file"
    private_dns_zone_ids = [var.file_private_dns_zone_id]
  }
}

resource "azurerm_monitor_diagnostic_setting" "share" {
  for_each                   = var.shares
  name                       = "to-security-logging"
  target_resource_id         = "${azurerm_storage_account.share[each.key].id}/fileServices/default"
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category_group = "allLogs"
  }
}

output "shares" {
  description = "Each share's NFS path, which resolves to its private endpoint."
  value       = { for k, s in var.shares : k => "${s.account_name}.file.core.usgovcloudapi.net:/${s.account_name}/${s.share_name}" }
}
