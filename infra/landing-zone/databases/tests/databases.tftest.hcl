# Tests for the managed PostgreSQL servers, against a mock provider so they need no
# tenant. Run from infra/landing-zone/databases: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-databases/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-psql-kestrel-dtrack"
      principal_id = "00000000-0000-0000-0000-000000000702"
    }
  }
  mock_resource "azurerm_postgresql_flexible_server" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-databases/providers/Microsoft.DBforPostgreSQL/flexibleServers/psql-kestrel-dtrack" }
  }
}

variables {
  state_passphrase        = "test-only-passphrase"
  administrator_passwords = { dtrack = "test-only-password", confluence = "test-only-password" }
}

run "the_server_is_private_and_on_its_own_key" {
  command = plan

  assert {
    condition     = azurerm_postgresql_flexible_server.this["dtrack"].public_network_access_enabled == false
    error_message = "The server must take no public connections."
  }

  assert {
    condition     = endswith(azurerm_postgresql_flexible_server.this["dtrack"].customer_managed_key[0].key_vault_key_id, "/keys/dtrack-db")
    error_message = "The server's data and backups must be encrypted under its own key."
  }

  assert {
    condition     = endswith(azurerm_postgresql_flexible_server.this["confluence"].customer_managed_key[0].key_vault_key_id, "/keys/confluence-db") && azurerm_postgresql_flexible_server.this["confluence"].public_network_access_enabled == false
    error_message = "Confluence's server must be private and encrypted under its own key."
  }

  assert {
    condition     = azurerm_role_assignment.server_key["dtrack"].role_definition_name == "Key Vault Crypto Service Encryption User" && endswith(azurerm_role_assignment.server_key["dtrack"].scope, "/keys/dtrack-db")
    error_message = "The server's identity may only wrap and unwrap with its own key."
  }

  assert {
    condition     = azurerm_private_endpoint.server["dtrack"].private_service_connection[0].subresource_names == tolist(["postgresqlServer"])
    error_message = "The server is reached through a private endpoint."
  }
}

run "connections_need_tls_1_2_and_administrators_use_entra" {
  command = plan

  assert {
    condition     = azurerm_postgresql_flexible_server_configuration.this["dtrack/require_secure_transport"].value == "on" && azurerm_postgresql_flexible_server_configuration.this["dtrack/ssl_min_protocol_version"].value == "TLSv1.2"
    error_message = "Every connection must use TLS 1.2 or later."
  }

  assert {
    condition     = azurerm_postgresql_flexible_server.this["dtrack"].authentication[0].active_directory_auth_enabled && azurerm_postgresql_flexible_server_active_directory_administrator.tier0["dtrack"].object_id == "00000000-0000-0000-0000-000000000099"
    error_message = "Administrators sign in with Entra ID through the Tier 0 group."
  }

  assert {
    condition     = azurerm_postgresql_flexible_server_configuration.this["dtrack/azure.extensions"].value == "PG_TRGM,PGAUDIT" && azurerm_postgresql_flexible_server_configuration.this["confluence/azure.extensions"].value == "PGAUDIT"
    error_message = "Only the extensions each application needs, and pgaudit, are allowed."
  }

  assert {
    condition     = alltrue([for k in ["dtrack", "confluence"] : azurerm_postgresql_flexible_server_configuration.this["${k}/pgaudit.log"].value == "DDL,ROLE" && strcontains(azurerm_postgresql_flexible_server_configuration.this["${k}/shared_preload_libraries"].value, "pgaudit")])
    error_message = "Every server loads pgaudit and records DDL and role changes."
  }

  assert {
    condition     = alltrue([for k in ["dtrack", "confluence"] : alltrue([for p in ["log_connections", "log_disconnections", "log_checkpoints"] : azurerm_postgresql_flexible_server_configuration.this["${k}/${p}"].value == "on"])])
    error_message = "Every server logs connections, disconnections, and checkpoints, as the database baseline requires."
  }

  assert {
    condition     = azurerm_postgresql_flexible_server.this["dtrack"].high_availability[0].mode == "ZoneRedundant" && azurerm_postgresql_flexible_server.this["dtrack"].backup_retention_days == 35
    error_message = "The server runs zone-redundant and keeps 35 days of backups."
  }
}

run "an_unsupported_version_is_refused" {
  command = plan

  variables {
    servers = { dtrack = { version = "13", sku_name = "GP_Standard_D2ds_v5", storage_mb = 65536, key_name = "dtrack-db", database = "dtrack", extensions = ["PG_TRGM"] } }
  }

  expect_failures = [var.servers]
}

run "a_burstable_tier_is_refused" {
  command = plan

  variables {
    servers = { dtrack = { version = "17", sku_name = "B_Standard_B1ms", storage_mb = 65536, key_name = "dtrack-db", database = "dtrack", extensions = ["PG_TRGM"] } }
  }

  expect_failures = [var.servers]
}

run "a_public_dns_zone_is_refused" {
  command = plan

  variables {
    postgres_private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/postgres.database.usgovcloudapi.net"
  }

  expect_failures = [var.postgres_private_dns_zone_id]
}

# RC-1.5.1. Retagging a server moves it to its new objective's policy, here the 7-day
# policy's 7 daily copies.
run "retention_follows_the_recovery_objective_tag" {
  command = plan

  variables {
    tags = {
      owner-team          = "Platform"
      segment             = "Platform Dev/Test"
      environment         = "devtest"
      classification      = "CUI"
      mission-criticality = "administrative"
      recovery-objective  = "7d"
      exposure            = "internal"
      end-of-support      = "service-managed"
    }
  }

  assert {
    condition     = alltrue([for k, s in azurerm_postgresql_flexible_server.this : s.backup_retention_days == 7])
    error_message = "A server tagged 7d keeps the 7-day policy's 7 days of point-in-time restore."
  }
}
