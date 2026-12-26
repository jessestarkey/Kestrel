# Tests for the immutable backup store, against a mock provider so they need no tenant.
# Run from infra/landing-zone/backup: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-backup-az/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-kestrel-backup-az"
      principal_id = "00000000-0000-0000-0000-000000000503"
    }
  }
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-backup-az/providers/Microsoft.Storage/storageAccounts/stkestrelbackupaz" }
  }
  mock_resource "azurerm_storage_container" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-backup-az/providers/Microsoft.Storage/storageAccounts/stkestrelbackupaz/blobServices/default/containers/confluence-shared-home" }
  }
  mock_resource "azurerm_role_definition" {
    defaults = { role_definition_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000004/providers/Microsoft.Authorization/roleDefinitions/00000000-0000-0000-0000-000000000602" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_store_is_in_the_second_region" {
  command = plan

  assert {
    condition     = azurerm_storage_account.backup.location == "usgovarizona" && azurerm_storage_account.backup.name == "stkestrelbackupaz"
    error_message = "The store sits in US Gov Arizona, where KESTREL recovers to."
  }
  assert {
    condition     = azurerm_role_assignment.backup_key.scope == "${var.recovery_key_vault_id}/keys/backup" && endswith(azurerm_storage_account.backup.customer_managed_key[0].key_vault_key_id, "kv-kdr-plat-prod.vault.usgovcloudapi.net/keys/backup")
    error_message = "The account reads its key from Platform Prod's recovery vault, also in Arizona."
  }
}

run "copies_cannot_be_changed_or_deleted" {
  command = plan

  assert {
    condition     = azurerm_storage_container_immutability_policy.confluence.locked && azurerm_storage_container_immutability_policy.confluence.immutability_period_in_days == 365
    error_message = "The shared home's copy is locked for the 4h policy's year, and the lock cannot be removed."
  }
  assert {
    condition     = keys(azurerm_storage_container_immutability_policy.service) == ["artifactory", "gitlab", "jira-database", "jira-shared-home"] && alltrue([for p in azurerm_storage_container_immutability_policy.service : p.locked && p.immutability_period_in_days == 365])
    error_message = "Every other backup job's container is locked for its system's 4h policy year (SAR-2030-004)."
  }
  assert {
    condition     = azurerm_storage_account.backup.blob_properties[0].versioning_enabled && azurerm_storage_account.backup.blob_properties[0].change_feed_enabled
    error_message = "Versioning keeps every prior copy, and the change feed records every write."
  }
  assert {
    condition     = !anytrue([for a in tolist(azurerm_role_definition.writer.permissions[0].data_actions) : endswith(a, "/delete")])
    error_message = "The backup writer role writes and reads, with no delete."
  }
}

run "the_account_is_private_and_keyless" {
  command = plan

  assert {
    condition     = !azurerm_storage_account.backup.public_network_access_enabled && !azurerm_storage_account.backup.shared_access_key_enabled && !azurerm_storage_account.backup.allow_nested_items_to_be_public
    error_message = "The account is reached only through its private endpoint, with Entra ID."
  }
  assert {
    condition     = azurerm_private_endpoint.backup.subnet_id == var.recovery_private_endpoint_subnet_id
    error_message = "The private endpoint sits in the recovery network, which F20 and F49 reach."
  }
}

run "only_registered_jobs_write" {
  command = plan

  assert {
    condition     = keys(azurerm_role_assignment.writer) == ["artifactory-backup/artifactory", "confluence-backup/confluence-shared-home", "gitlab-backup/gitlab", "jira-backup/jira-database", "jira-backup/jira-shared-home"]
    error_message = "Only the registered backup jobs write, each to its own container, from the workload identity register."
  }
  assert {
    condition     = azurerm_role_assignment.veeam.role_definition_name == "Storage Blob Data Contributor"
    error_message = "Veeam manages its own container's versions, which their locks still protect."
  }
}

run "only_veeam_may_set_its_locks" {
  command = plan

  assert {
    condition     = length(azurerm_role_definition.veeam_immutability.permissions[0].data_actions) == 1 && contains(azurerm_role_definition.veeam_immutability.permissions[0].data_actions, "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/immutableStorage/runAsSuperUser/action")
    error_message = "The immutability role carries only the action that sets a version's lock (RC-2.3.1)."
  }
  assert {
    condition     = azurerm_role_assignment.veeam_immutability.principal_id == var.veeam_principal_id && azurerm_role_assignment.veeam_immutability.scope == azurerm_storage_container.veeam.id
    error_message = "Only Veeam's application holds it, on its own container."
  }
  assert {
    condition     = length(azurerm_storage_account.backup.blob_properties[0].delete_retention_policy) == 0
    error_message = "Blob soft delete stays off, which Veeam requires (Veeam KB 4416)."
  }
}

run "the_account_firewall_denies_by_default" {
  command = plan

  assert {
    condition     = azurerm_storage_account.backup.network_rules[0].default_action == "Deny" && azurerm_storage_account.backup.network_rules[0].bypass == toset(["None"])
    error_message = "The account's firewall denies every source, with no trusted service exception (NE-2.3.1)."
  }
}

run "destructive_vault_operations_need_the_guard" {
  command = plan

  assert {
    condition     = length(azurerm_data_protection_resource_guard.backup.vault_critical_operation_exclusion_list) == 0 && azurerm_data_protection_resource_guard.backup.name == "rguard-kestrel-backup"
    error_message = "The Resource Guard excludes no critical operation, so every one needs a Tier 0 grant (RC-2.1.2)."
  }
  assert {
    condition     = azurerm_resource_group.guard.name != azurerm_resource_group.backup.name && azurerm_resource_group.guard.location == "usgovarizona"
    error_message = "The guard sits in its own resource group, apart from the vaults it protects."
  }
  assert {
    condition     = azurerm_management_lock.guard.lock_level == "CanNotDelete"
    error_message = "A delete lock keeps the guard from removal by anyone without Owner or User Access Administrator."
  }
}
