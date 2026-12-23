# Tests for the agent tool sandboxes, against a mock provider so they need no tenant.
# Run from infra/landing-zone/agent-tools: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000010/resourceGroups/rg-mt2-prod-agent-tools/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-mock"
      principal_id = "00000000-0000-0000-0000-0000000000aa"
    }
  }
}

variables {
  state_passphrase  = "test-only-passphrase"
  registry_password = "test-only-token"
}

run "every_tool_class_has_its_own_private_group_and_identity" {
  command = plan

  assert {
    condition     = length(azurerm_container_group.tool) == 4 && length(azurerm_user_assigned_identity.tool) == 4
    error_message = "Each of the four tool classes runs in its own container group under its own identity."
  }
  assert {
    condition     = alltrue([for g in azurerm_container_group.tool : g.ip_address_type == "Private" && length(g.subnet_ids) == 1])
    error_message = "No tool group has a public address, and each sits in the agent-tools subnet."
  }
}

run "groups_are_encrypted_and_bounded" {
  command = plan

  assert {
    condition     = alltrue([for g in azurerm_container_group.tool : g.key_vault_key_id == var.key_vault_key_id])
    error_message = "Every tool group is encrypted under Mission Team 2 Prod's cmk-data key."
  }
  assert {
    condition     = alltrue([for k, g in azurerm_container_group.tool : g.container[0].cpu <= 1 && g.container[0].memory <= 1])
    error_message = "Each tool's CPU and memory stay within the contract's small limits."
  }
  assert {
    condition     = alltrue([for g in azurerm_container_group.tool : startswith(g.container[0].image, "artifactory.kestrel.mil/")])
    error_message = "Tool images come only from Artifactory."
  }
}

run "the_key_role_is_the_delegate_role_only" {
  command = plan

  assert {
    condition     = azurerm_role_assignment.key.role_definition_name == "Key Vault Crypto Service Encryption User"
    error_message = "The key identity may only wrap and unwrap with the key."
  }
}

run "a_public_registry_is_refused" {
  command = plan

  variables {
    registry_server = "docker.io"
  }

  expect_failures = [var.registry_server]
}

run "another_subnet_is_refused" {
  command = plan

  variables {
    agent_tools_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000010/resourceGroups/rg-mt2-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-mt2-prod/subnets/aks"
  }

  expect_failures = [var.agent_tools_subnet_id]
}
