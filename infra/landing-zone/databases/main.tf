# KESTREL's managed PostgreSQL servers, in Platform Prod. AP-5.12.1.
#
# Each server is an Azure Database for PostgreSQL flexible server, reached only through a
# private endpoint in Platform Prod, with public access off. Its data and backups are
# encrypted under its own customer-managed key from the HSMs, which only the server's
# identity may use (KMP, Section 2). Connections must use TLS 1.2 or later. Administrators
# sign in with Entra ID through the Tier 0 group, and password sign-in stays on only for
# the application's own database role, which Dependency-Track needs. The administrator
# password is supplied by the pipeline from Key Vault, and state is encrypted. Every server
# sends its logs to the security workspace, including pgaudit's records (DI-3.3.2).
#
# Today one server holds Dependency-Track's database. A later service adds its own entry
# to servers, with its own key.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

# Each server's backup retention comes from the backup policy its recovery-objective tag
# names, in infra/backup/policies.yaml, so a retagged server takes its new policy on the
# next apply. The service keeps 7 to 35 days of point-in-time restore. RC-1.5.1.
locals {
  backup_policy         = yamldecode(file("${path.module}/../../backup/policies.yaml")).policies[var.tags["recovery-objective"]]
  backup_retention_days = min(35, max(7, local.backup_policy.retention.daily))
}

resource "azurerm_resource_group" "databases" {
  name     = "rg-plat-prod-databases"
  location = var.location
  tags     = var.tags
}

# Each server's identity, which may use only that server's key.
resource "azurerm_user_assigned_identity" "server" {
  for_each            = var.servers
  name                = "id-psql-kestrel-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.databases.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "server_key" {
  for_each             = var.servers
  scope                = "${var.key_vault_id}/keys/${each.value.key_name}"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.server[each.key].principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_postgresql_flexible_server" "this" {
  for_each                      = var.servers
  name                          = "psql-kestrel-${each.key}"
  location                      = var.location
  resource_group_name           = azurerm_resource_group.databases.name
  version                       = each.value.version
  sku_name                      = each.value.sku_name
  storage_mb                    = each.value.storage_mb
  auto_grow_enabled             = true
  backup_retention_days         = local.backup_retention_days
  public_network_access_enabled = false
  administrator_login           = "kestreladmin"
  administrator_password        = var.administrator_passwords[each.key]
  tags                          = var.tags

  authentication {
    active_directory_auth_enabled = true
    password_auth_enabled         = true
    tenant_id                     = var.tenant_id
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.server[each.key].id]
  }

  customer_managed_key {
    key_vault_key_id                  = "${trimsuffix(var.key_vault_uri, "/")}/keys/${each.value.key_name}"
    primary_user_assigned_identity_id = azurerm_user_assigned_identity.server[each.key].id
  }

  high_availability {
    mode = "ZoneRedundant"
  }

  maintenance_window {
    day_of_week  = 0
    start_hour   = 2
    start_minute = 0
  }

  lifecycle {
    ignore_changes = [zone, high_availability[0].standby_availability_zone]
  }

  depends_on = [azurerm_role_assignment.server_key]
}

# TLS 1.2 or later on every connection (KMP, Section 1), and only the extensions each
# server's application needs, plus pgaudit. The database baseline (DI-3.3.2) logs every
# connection and disconnection, and pgaudit records DDL and role changes, which only the
# engine sees. pgaudit is allow-listed, loaded at start, and created in each database
# by the Tier 0 administrator, as Microsoft's audit logging page describes.
locals {
  parameters = merge([for k, s in var.servers : {
    "${k}/require_secure_transport" = { server = k, name = "require_secure_transport", value = "on" }
    "${k}/ssl_min_protocol_version" = { server = k, name = "ssl_min_protocol_version", value = "TLSv1.2" }
    "${k}/azure.extensions"         = { server = k, name = "azure.extensions", value = join(",", concat(s.extensions, ["PGAUDIT"])) }
    "${k}/shared_preload_libraries" = { server = k, name = "shared_preload_libraries", value = "pg_stat_statements,pgaudit" }
    "${k}/pgaudit.log"              = { server = k, name = "pgaudit.log", value = "DDL,ROLE" }
    "${k}/log_connections"          = { server = k, name = "log_connections", value = "on" }
    "${k}/log_disconnections"       = { server = k, name = "log_disconnections", value = "on" }
    "${k}/log_checkpoints"          = { server = k, name = "log_checkpoints", value = "on" }
  }]...)
}

resource "azurerm_postgresql_flexible_server_configuration" "this" {
  for_each  = local.parameters
  server_id = azurerm_postgresql_flexible_server.this[each.value.server].id
  name      = each.value.name
  value     = each.value.value
}

resource "azurerm_postgresql_flexible_server_database" "this" {
  for_each  = var.servers
  name      = each.value.database
  server_id = azurerm_postgresql_flexible_server.this[each.key].id
  charset   = "UTF8"
  collation = "en_US.utf8"
}

resource "azurerm_postgresql_flexible_server_active_directory_administrator" "tier0" {
  for_each            = var.servers
  server_name         = azurerm_postgresql_flexible_server.this[each.key].name
  resource_group_name = azurerm_resource_group.databases.name
  tenant_id           = var.tenant_id
  object_id           = var.admin_group_object_id
  principal_name      = "KESTREL Tier 0 administrators"
  principal_type      = "Group"
}

resource "azurerm_private_endpoint" "server" {
  for_each            = var.servers
  name                = "pe-psql-kestrel-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.databases.name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "psql-kestrel-${each.key}"
    private_connection_resource_id = azurerm_postgresql_flexible_server.this[each.key].id
    subresource_names              = ["postgresqlServer"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "postgres"
    private_dns_zone_ids = [var.postgres_private_dns_zone_id]
  }
}

resource "azurerm_monitor_diagnostic_setting" "server" {
  for_each                   = var.servers
  name                       = "to-security-logging"
  target_resource_id         = azurerm_postgresql_flexible_server.this[each.key].id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category_group = "allLogs"
  }
}

output "fqdns" {
  description = "Each server's host name, which resolves to its private endpoint."
  value       = { for k, s in azurerm_postgresql_flexible_server.this : k => s.fqdn }
}
