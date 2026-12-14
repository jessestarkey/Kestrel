# Tests for the spoke Key Vault module, against a mock provider so they need no tenant.
# Run from this directory: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_key_vault" {
    defaults = {
      id        = "/subscriptions/00000000-0000-0000-0000-000000000006/resourceGroups/rg-plat-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-plat-prod"
      vault_uri = "https://kv-kestrel-plat-prod.vault.usgovcloudapi.net/"
    }
  }
  mock_resource "azurerm_role_definition" {
    defaults = { role_definition_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000006/providers/Microsoft.Authorization/roleDefinitions/11111111-1111-1111-1111-111111111111" }
  }
}

# Platform Prod's values, from spokes/plat-prod.tfvars and spokes/common.tfvars.
variables {
  spoke_name                  = "plat-prod"
  private_ip_address          = "10.20.75.250"
  location                    = "usgovvirginia"
  tenant_id                   = "00000000-0000-0000-0000-000000000000"
  private_endpoint_subnet_id  = "/subscriptions/00000000-0000-0000-0000-000000000006/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod/subnets/snet-private-endpoints"
  vault_private_dns_zone_id   = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.usgovcloudapi.net"
  log_analytics_workspace_id  = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
  tier0_admin_group_object_id = "00000000-0000-0000-0000-000000000099"
  tags                        = { owner-team = "Platform" }
  generated_keys = {
    release-signing = { type = "EC-HSM", operations = ["sign", "verify"], rotate_days = 365 }
  }
  workload_grants = {
    release-signing-signer = { principal_id = "00000000-0000-0000-0000-000000000201", object_kind = "key", object_name = "release-signing", role = "Key Vault Crypto User" }
  }
}

run "vault_is_premium_private_and_protected" {
  command = apply

  assert {
    condition     = azurerm_key_vault.this.sku_name == "premium"
    error_message = "Spoke vaults use the Premium tier, whose keys are HSM-backed (KMP, Section 2)."
  }
  assert {
    condition     = azurerm_key_vault.this.public_network_access_enabled == false && azurerm_key_vault.this.network_acls[0].default_action == "Deny" && azurerm_key_vault.this.network_acls[0].bypass == "None"
    error_message = "The vault must be reachable only through its private endpoint."
  }
  assert {
    condition     = azurerm_key_vault.this.purge_protection_enabled && azurerm_key_vault.this.soft_delete_retention_days == 90
    error_message = "Purge protection and soft delete must be on."
  }
  assert {
    condition     = azurerm_key_vault.this.rbac_authorization_enabled
    error_message = "The vault must authorize through Entra ID roles, not access policies."
  }
  assert {
    condition     = azurerm_private_endpoint.vault.private_service_connection[0].subresource_names == tolist(["vault"])
    error_message = "The private endpoint must connect to the vault."
  }
  assert {
    condition     = azurerm_private_endpoint.vault.ip_configuration[0].private_ip_address == "10.20.75.250" && azurerm_private_endpoint.vault.ip_configuration[0].subresource_name == "vault"
    error_message = "The vault's endpoint must take the fixed address the rule base records, so the NSG can name it (DA-3.11.1)."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.vault.log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "Every vault operation must reach the security logging workspace."
  }
}

run "administrators_cannot_read_secrets_or_use_keys" {
  command = plan

  assert {
    condition = length(setintersection(toset(azurerm_role_definition.key_admin.permissions[0].data_actions), toset([
      "Microsoft.KeyVault/vaults/secrets/getSecret/action",
      "Microsoft.KeyVault/vaults/keys/encrypt/action",
      "Microsoft.KeyVault/vaults/keys/decrypt/action",
      "Microsoft.KeyVault/vaults/keys/sign/action",
      "Microsoft.KeyVault/vaults/keys/wrap/action",
      "Microsoft.KeyVault/vaults/keys/unwrap/action",
      "Microsoft.KeyVault/vaults/keys/release/action",
      "Microsoft.KeyVault/vaults/secrets/*",
      "Microsoft.KeyVault/vaults/keys/*",
      "Microsoft.KeyVault/vaults/*",
    ]))) == 0
    error_message = "The key administrator role must not read secrets, use keys, or hold wildcards."
  }
  assert {
    condition     = azurerm_pim_eligible_role_assignment.tier0.principal_id == var.tier0_admin_group_object_id
    error_message = "Only the Tier 0 group is eligible for key administration."
  }
}

run "keys_are_cnsa_and_rotate" {
  command = plan

  assert {
    condition     = azurerm_key_vault_key.generated["release-signing"].key_type == "EC-HSM" && azurerm_key_vault_key.generated["release-signing"].curve == "P-384"
    error_message = "EC keys are HSM-backed and use P-384."
  }
  assert {
    condition     = azurerm_key_vault_key.generated["release-signing"].rotation_policy[0].automatic[0].time_after_creation == "P365D"
    error_message = "Generated keys rotate on the KMP's cadence."
  }
}

run "grants_are_one_object_each" {
  command = plan

  assert {
    condition     = endswith(azurerm_role_assignment.workload["release-signing-signer"].scope, "/keys/release-signing")
    error_message = "A workload grant is scoped to one key, not the vault."
  }
}

run "weak_rsa_key_is_rejected" {
  command = plan
  variables {
    generated_keys = { weak = { type = "RSA-HSM", size = 2048, operations = ["sign"], rotate_days = 365 } }
  }
  expect_failures = [var.generated_keys]
}

run "software_key_is_rejected" {
  command = plan
  variables {
    generated_keys = { soft = { type = "RSA", size = 3072, operations = ["sign"], rotate_days = 365 } }
  }
  expect_failures = [var.generated_keys]
}

run "admin_role_for_a_workload_is_rejected" {
  command = plan
  variables {
    workload_grants = { bad = { principal_id = "00000000-0000-0000-0000-000000000201", object_kind = "key", object_name = "release-signing", role = "Key Vault Administrator" } }
  }
  expect_failures = [var.workload_grants]
}

run "secrets_officer_on_a_key_is_rejected" {
  command = plan
  variables {
    workload_grants = { bad = { principal_id = "00000000-0000-0000-0000-000000000201", object_kind = "key", object_name = "release-signing", role = "Key Vault Secrets Officer" } }
  }
  expect_failures = [var.workload_grants]
}

run "whole_vault_grant_is_rejected" {
  command = plan
  variables {
    workload_grants = { bad = { principal_id = "00000000-0000-0000-0000-000000000201", object_kind = "vault", object_name = "", role = "Key Vault Secrets User" } }
  }
  expect_failures = [var.workload_grants]
}

run "a_recovery_vault_takes_its_own_name" {
  command = plan

  variables {
    spoke_name = "mt1-devtest-dr"
    vault_name = "kv-kdr-mt1-devtest"
    location   = "usgovarizona"
  }

  assert {
    condition     = azurerm_key_vault.this.name == "kv-kdr-mt1-devtest" && azurerm_key_vault.this.location == "usgovarizona"
    error_message = "A recovery vault keeps its own short name in the second region."
  }
}

run "an_overlong_vault_name_is_refused" {
  command = plan

  variables {
    spoke_name = "mt1-devtest-dr"
  }

  expect_failures = [azurerm_key_vault.this]
}

run "humans_hold_no_standing_vault_access" {
  command = plan

  assert {
    condition     = azurerm_pim_eligible_role_assignment.tier0.schedule[0].expiration[0].duration_days <= 90
    error_message = "The key administrator eligibility lapses within the quarterly review's 90 days."
  }
  assert {
    condition     = azurerm_role_management_policy.key_admin.activation_rules[0].maximum_duration == "PT1H" && azurerm_role_management_policy.key_admin.activation_rules[0].require_approval
    error_message = "Activating key administration is Tier 0: one hour, with approval."
  }
}

run "an_endpoint_address_that_is_not_one_address_is_refused" {
  command = plan

  variables {
    private_ip_address = "10.20.75.0/24"
  }

  expect_failures = [var.private_ip_address]
}
