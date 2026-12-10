# Tests for the NFS file shares, against a mock provider so they need no tenant. Run from
# infra/landing-zone/file-shares: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-file-shares/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-st-confluence"
      principal_id = "00000000-0000-0000-0000-000000000704"
    }
  }
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-file-shares/providers/Microsoft.Storage/storageAccounts/stkestrelconfhomeva" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_share_is_private_encrypted_and_on_its_own_key" {
  command = plan

  assert {
    condition     = azurerm_storage_account.share["confluence"].public_network_access_enabled == false && azurerm_storage_account.share["confluence"].network_rules[0].default_action == "Deny"
    error_message = "The account must take no public connections."
  }

  assert {
    condition     = azurerm_storage_account.share["confluence"].https_traffic_only_enabled && azurerm_storage_account.share["confluence"].min_tls_version == "TLS1_2"
    error_message = "Secure transfer must stay required, so every NFS mount uses encryption in transit."
  }

  assert {
    condition     = azurerm_storage_account.share["confluence"].shared_access_key_enabled == false
    error_message = "Shared keys must stay off."
  }

  assert {
    condition     = endswith(azurerm_storage_account.share["confluence"].customer_managed_key[0].key_vault_key_id, "/keys/confluence-home") && endswith(azurerm_role_assignment.account_key["confluence"].scope, "/keys/confluence-home")
    error_message = "The share must be encrypted under its own key, which only its identity may use."
  }

  assert {
    condition     = azurerm_storage_share.this["confluence"].enabled_protocol == "NFS"
    error_message = "Confluence's shared home is an NFS share."
  }

  assert {
    condition     = azurerm_private_endpoint.share["confluence"].private_service_connection[0].subresource_names == tolist(["file"])
    error_message = "The share is reached through a private endpoint."
  }
}

run "a_small_share_is_refused" {
  command = plan

  variables {
    shares = {
      confluence = { account_name = "stkestrelconfhomeva", share_name = "shared-home", quota_gb = 50, key_name = "confluence-home" }
    }
  }

  expect_failures = [var.shares]
}
