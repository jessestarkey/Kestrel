# Tests for the program evidence repository, against a mock provider so they need no
# tenant. Run from infra/landing-zone/evidence: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-evidence/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-kestrel-evidence"
      principal_id = "00000000-0000-0000-0000-000000000502"
    }
  }
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-evidence/providers/Microsoft.Storage/storageAccounts/stkestrelevidenceva" }
  }
  mock_resource "azurerm_storage_container" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-evidence/providers/Microsoft.Storage/storageAccounts/stkestrelevidenceva/blobServices/default/containers/evidence" }
  }
  mock_resource "azurerm_role_definition" {
    defaults = { role_definition_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000004/providers/Microsoft.Authorization/roleDefinitions/00000000-0000-0000-0000-000000000601" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "artifacts_cannot_be_changed_or_deleted" {
  command = plan

  assert {
    condition     = azurerm_storage_container_immutability_policy.evidence.locked && azurerm_storage_container_immutability_policy.evidence.immutability_period_in_days == 1095
    error_message = "The container's retention policy is locked at the three-year floor."
  }
  assert {
    condition     = !azurerm_storage_container_immutability_policy.evidence.protected_append_writes_all_enabled && !azurerm_storage_container_immutability_policy.evidence.protected_append_writes_enabled
    error_message = "No existing blob may be appended to while it is retained."
  }
  assert {
    condition     = azurerm_storage_account.evidence.blob_properties[0].versioning_enabled && azurerm_storage_account.evidence.blob_properties[0].change_feed_enabled && azurerm_storage_account.evidence.blob_properties[0].delete_retention_policy[0].days == 365
    error_message = "Versioning keeps each prior version, the change feed records every write and delete, and soft delete is a second guard."
  }
}

run "the_account_is_private_and_keyless" {
  command = plan

  assert {
    condition     = !azurerm_storage_account.evidence.public_network_access_enabled && !azurerm_storage_account.evidence.shared_access_key_enabled && !azurerm_storage_account.evidence.allow_nested_items_to_be_public
    error_message = "The account is reached only through its private endpoint, with Entra ID."
  }
  assert {
    condition     = azurerm_storage_account.evidence.infrastructure_encryption_enabled && endswith(azurerm_storage_account.evidence.customer_managed_key[0].key_vault_key_id, "/keys/evidence")
    error_message = "The account uses its own customer-managed key and infrastructure encryption."
  }
}

run "no_group_may_delete" {
  command = plan

  assert {
    condition     = !anytrue([for a in tolist(azurerm_role_definition.appender.permissions[0].data_actions) : endswith(a, "/delete")])
    error_message = "The appender role adds and reads, with no delete."
  }
  assert {
    condition     = azurerm_role_assignment.access["SCA reads evidence"].role_definition_name == "Storage Blob Data Reader"
    error_message = "The SCA only reads."
  }
  assert {
    condition     = keys(azurerm_role_assignment.filer) == ["runner-platform", "runner-release"] && alltrue([for k, a in azurerm_role_assignment.filer : a.role_definition_id == azurerm_role_definition.appender.role_definition_resource_id])
    error_message = "Only the evidence filing and collection jobs' runners append, from the workload identity register."
  }
}

run "a_period_below_the_floor_is_refused" {
  command = plan

  variables {
    immutability_period_in_days = 365
  }

  expect_failures = [var.immutability_period_in_days]
}

run "a_delete_role_is_refused" {
  command = plan

  variables {
    access = { "Security Team" = { group_object_id = "00000000-0000-0000-0000-00000000a030", role = "Storage Blob Data Contributor" } }
  }

  expect_failures = [var.access]
}

run "the_account_firewall_denies_by_default" {
  command = plan

  assert {
    condition     = azurerm_storage_account.evidence.network_rules[0].default_action == "Deny" && azurerm_storage_account.evidence.network_rules[0].bypass == toset(["None"])
    error_message = "The account's firewall denies every source, with no trusted service exception (NE-2.3.1)."
  }
}
