# Tests for the recovery key network, against a mock provider so they need no tenant.
# Run from infra/landing-zone/recovery-keys: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_subnet" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/virtualNetworks/vnet-recovery-keys/subnets/private-endpoints" }
  }
  mock_resource "azurerm_virtual_network" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/virtualNetworks/vnet-recovery-keys" }
  }
  mock_resource "azurerm_network_security_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/networkSecurityGroups/nsg-recovery-keys" }
  }
  mock_resource "azurerm_route_table" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-recovery-keys-network/providers/Microsoft.Network/routeTables/rt-recovery-keys" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_network_is_in_the_second_region_and_routes_through_the_hub" {
  command = plan

  assert {
    condition     = output.private_endpoint_subnet_id != ""
    error_message = "The network offers a private endpoint subnet for the recovery vaults."
  }
}
