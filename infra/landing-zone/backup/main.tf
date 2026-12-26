# The immutable backup store in the second IL5 region, US Gov Arizona. RC-1.2.1.
#
# Copies that leave the data center and the cloud land here, in the region KESTREL
# recovers to, so a loss of US Gov Virginia or of the data center still leaves a copy.
# The account keeps blob versions, and version-level immutability is enabled on it, so
# a locked version cannot be changed or deleted until its period ends:
#   - veeam holds the data center's copies over F20. Veeam sets each version's lock
#     itself and manages the container's data alone, so the container has no default
#     retention, as Veeam requires. Those per-version locks are unlocked, so this copy is
#     in governance mode, and the alternate site's object-locked bucket holds each set's
#     compliance-mode copy (RC-2.3.1, infra/backup/immutability.yaml).
#   - confluence-shared-home holds the copy of Confluence's NFS shared home, which the
#     backup job in the confluence namespace syncs every 15 minutes over F49. Its default
#     policy locks every version for the 4h policy's year, and the policy is locked.
#   - gitlab, artifactory, jira-shared-home, and jira-database hold the copies the other
#     jobs outside Veeam write, each over F49 under its own identity and each locked like
#     the shared home's (infra/backup/jobs.yaml).
#
# The account is encrypted with the backup key from Platform Prod's recovery vault, which
# is also in Arizona, so a recovery never waits on Virginia for a key. Nothing signs in
# with a shared key, and the account is reached only through its private endpoint in the
# recovery network.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

locals {
  policies = yamldecode(file("${path.module}/../../backup/policies.yaml")).policies
  jobs     = yamldecode(file("${path.module}/../../backup/jobs.yaml"))
  # Workload identities with a grant on this store, from infra/identity/workloads.yaml.
  writers = {
    for w in yamldecode(file("${path.module}/../../identity/workloads.yaml")).identities :
    w.name => w.backup_grants if length(try(w.backup_grants, [])) > 0
  }
}

resource "azurerm_resource_group" "backup" {
  name     = "rg-plat-prod-backup-az"
  location = "usgovarizona"
  tags     = var.tags
}

resource "azurerm_user_assigned_identity" "backup" {
  name                = "id-kestrel-backup-az"
  location            = azurerm_resource_group.backup.location
  resource_group_name = azurerm_resource_group.backup.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "backup_key" {
  scope                = "${var.recovery_key_vault_id}/keys/backup"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.backup.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_storage_account" "backup" {
  name                              = "stkestrelbackupaz"
  location                          = azurerm_resource_group.backup.location
  resource_group_name               = azurerm_resource_group.backup.name
  account_tier                      = "Standard"
  account_replication_type          = "LRS"
  min_tls_version                   = "TLS1_2"
  https_traffic_only_enabled        = true
  infrastructure_encryption_enabled = true
  shared_access_key_enabled         = false
  allow_nested_items_to_be_public   = false
  cross_tenant_replication_enabled  = false
  public_network_access_enabled     = false
  tags                              = var.tags

  # The account's own firewall denies everything, with no trusted service exception, so
  # the private endpoint is its only way in even if public access were turned on. NE-2.3.1.
  network_rules {
    default_action = "Deny"
    bypass         = ["None"]
  }

  # Version-level immutability, with no account-wide default. Each container sets its own
  # default, or none where Veeam sets every version's lock itself.
  immutability_policy {
    state                         = "Disabled"
    period_since_creation_in_days = 1
    allow_protected_append_writes = false
  }

  # No blob soft delete, which Veeam does not support on its repositories (Veeam KB 4416).
  # Every copy is a locked version, so soft delete would add nothing a lock does not.
  blob_properties {
    versioning_enabled  = true
    change_feed_enabled = true
    container_delete_retention_policy {
      days = 35
    }
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.backup.id]
  }

  customer_managed_key {
    key_vault_key_id          = "${trimsuffix(var.recovery_key_vault_uri, "/")}/keys/backup"
    user_assigned_identity_id = azurerm_user_assigned_identity.backup.id
  }

  depends_on = [azurerm_role_assignment.backup_key]
}

resource "azurerm_storage_container" "veeam" {
  name                  = local.jobs.veeam.repositories["azure-arizona"].container
  storage_account_id    = azurerm_storage_account.backup.id
  container_access_type = "private"
}

resource "azurerm_storage_container" "confluence" {
  name                  = "confluence-shared-home"
  storage_account_id    = azurerm_storage_account.backup.id
  container_access_type = "private"
}

# Every version of the shared home's copy is locked for the 4h policy's immutable period.
# Locked, so the period can be lengthened but never shortened or removed.
resource "azurerm_storage_container_immutability_policy" "confluence" {
  storage_container_resource_manager_id = azurerm_storage_container.confluence.id
  immutability_period_in_days           = local.policies["4h"].immutable_days
  locked                                = true
  protected_append_writes_all_enabled   = false
  protected_append_writes_enabled       = false
}

# Every other job outside Veeam that writes here has its own container, named by its store
# in jobs.yaml, and each is locked like the shared home's for its system's policy.
# RC-1.2.1, under SAR-2030-004: GitLab, Artifactory, and Jira's shared home and database.
locals {
  objectives = { for s in yamldecode(file("${path.module}/../../backup/coverage.yaml")).systems : s.name => s.recovery_objective }
  service_containers = {
    for j in local.jobs.jobs : j.store.container => local.objectives[j.system]
    if try(j.store.storage_account, "") == "stkestrelbackupaz" && j.store.container != "confluence-shared-home"
  }
}

resource "azurerm_storage_container" "service" {
  for_each              = local.service_containers
  name                  = each.key
  storage_account_id    = azurerm_storage_account.backup.id
  container_access_type = "private"
}

resource "azurerm_storage_container_immutability_policy" "service" {
  for_each                              = local.service_containers
  storage_container_resource_manager_id = azurerm_storage_container.service[each.key].id
  immutability_period_in_days           = local.policies[each.value].immutable_days
  locked                                = true
  protected_append_writes_all_enabled   = false
  protected_append_writes_enabled       = false
}

# Write and read, with no delete. A sync job can add a new version of a changed file but
# cannot remove one, even after its lock ends.
resource "azurerm_role_definition" "writer" {
  name        = "KESTREL Backup Writer"
  scope       = azurerm_storage_account.backup.id
  description = "Write and read backup copies in the immutable backup store, with no delete."

  permissions {
    actions = ["Microsoft.Storage/storageAccounts/blobServices/containers/read"]
    data_actions = [
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read",
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/write",
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/add/action",
    ]
  }

  assignable_scopes = [azurerm_storage_account.backup.id]
}

resource "azurerm_role_assignment" "writer" {
  for_each = merge([
    for name, containers in local.writers : { for c in containers : "${name}/${c}" => { name = name, container = c } }
  ]...)
  scope              = "${azurerm_storage_account.backup.id}/blobServices/default/containers/${each.value.container}"
  role_definition_id = azurerm_role_definition.writer.role_definition_resource_id
  principal_id       = var.workload_principal_ids[each.value.name]
  principal_type     = "ServicePrincipal"
  description        = "From infra/identity/workloads.yaml"
}

# Veeam manages its container's data, including removing versions whose lock has ended,
# so its identity holds the data contributor role on that container alone. A version's
# lock still refuses any delete before its period ends.
resource "azurerm_role_assignment" "veeam" {
  scope                = azurerm_storage_container.veeam.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = var.veeam_principal_id
  principal_type       = "ServicePrincipal"
  description          = "The Veeam backup server's Entra ID application"
}

# Veeam sets and extends each version's lock itself, which Azure allows only with the
# runAsSuperUser action. RC-2.3.1. Azure creates such a per-version lock unlocked, and
# the same action can shorten or delete an unlocked lock, so this copy is held in
# governance mode (infra/backup/immutability.yaml). Only Veeam's application holds it,
# on its own container.
resource "azurerm_role_definition" "veeam_immutability" {
  name        = "KESTREL Veeam Immutability"
  scope       = azurerm_storage_account.backup.id
  description = "Set and extend the immutability policy on Veeam's backup versions."

  permissions {
    actions      = []
    data_actions = ["Microsoft.Storage/storageAccounts/blobServices/containers/blobs/immutableStorage/runAsSuperUser/action"]
  }

  assignable_scopes = [azurerm_storage_account.backup.id]
}

resource "azurerm_role_assignment" "veeam_immutability" {
  scope              = azurerm_storage_container.veeam.id
  role_definition_id = azurerm_role_definition.veeam_immutability.role_definition_resource_id
  principal_id       = var.veeam_principal_id
  principal_type     = "ServicePrincipal"
  description        = "The Veeam backup server's Entra ID application"
}

resource "azurerm_private_endpoint" "backup" {
  name                = "pe-${azurerm_storage_account.backup.name}"
  location            = azurerm_resource_group.backup.location
  resource_group_name = azurerm_resource_group.backup.name
  subnet_id           = var.recovery_private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = azurerm_storage_account.backup.name
    private_connection_resource_id = azurerm_storage_account.backup.id
    subresource_names              = ["blob"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "blob"
    private_dns_zone_ids = [var.blob_private_dns_zone_id]
  }
}

# Azure Backup's multi-user authorization. RC-2.1.2, under infra/backup/security.yaml.
# Every Recovery Services vault KESTREL creates is associated with this guard, so
# disabling soft delete, reducing retention, stopping protection, or disabling
# immutability needs a Tier 0 administrator to grant Backup MUA Operator on it through
# PIM for that one operation. No operation is excluded. The guard sits in its own
# resource group under a delete lock, which only Owner or User Access Administrator can
# remove, and only the Tier 0 group holds those.
resource "azurerm_resource_group" "guard" {
  name     = "rg-plat-prod-backup-guard"
  location = "usgovarizona"
  tags     = var.tags
}

resource "azurerm_data_protection_resource_guard" "backup" {
  name                                    = yamldecode(file("${path.module}/../../backup/security.yaml")).access.azure_backup.resource_guard.name
  resource_group_name                     = azurerm_resource_group.guard.name
  location                                = azurerm_resource_group.guard.location
  vault_critical_operation_exclusion_list = []
  tags                                    = var.tags
}

resource "azurerm_management_lock" "guard" {
  name       = "guard-cannot-delete"
  scope      = azurerm_data_protection_resource_guard.backup.id
  lock_level = "CanNotDelete"
  notes      = "RC-2.1.2. The Resource Guard behind every backup vault's multi-user authorization."
}

output "resource_guard_id" {
  description = "Every Recovery Services vault associates with this guard."
  value       = azurerm_data_protection_resource_guard.backup.id
}

output "account_id" {
  value = azurerm_storage_account.backup.id
}
