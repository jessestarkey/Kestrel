# Tests for KESTREL's private DNS, against a mock provider so they need no tenant.
# Run from infra/landing-zone/private-dns: tofu test

mock_provider "azurerm" {}

variables {
  state_passphrase = "test-only-passphrase"
}

run "every_zone_links_only_to_the_resolvers" {
  command = plan

  assert {
    condition     = length(azurerm_private_dns_zone_virtual_network_link.resolvers) == length(azurerm_private_dns_zone.this)
    error_message = "Every zone needs its link to the resolvers' network."
  }
  assert {
    condition     = alltrue([for l in values(azurerm_private_dns_zone_virtual_network_link.resolvers) : l.virtual_network_id == var.resolver_vnet_id])
    error_message = "Zones link only to Platform Prod, where the resolvers sit."
  }
  assert {
    condition     = alltrue([for l in values(azurerm_private_dns_zone_virtual_network_link.resolvers) : l.registration_enabled == false])
    error_message = "Automatic registration stays off, so only code adds records."
  }
}

run "the_vault_zone_and_every_spoke_zone_exist" {
  command = plan

  assert {
    condition     = contains(keys(azurerm_private_dns_zone.this), "privatelink.vaultcore.usgovcloudapi.net")
    error_message = "The spoke Key Vaults need the Government vault zone."
  }
  assert {
    condition     = alltrue([for s in var.spokes : contains(keys(azurerm_private_dns_zone.this), "${s}.az.kestrel.mil")])
    error_message = "Every spoke gets its own internal zone."
  }
}

run "a_public_zone_is_rejected" {
  command = plan
  variables {
    private_endpoint_zones = ["kestrel.mil"]
  }
  expect_failures = [var.private_endpoint_zones]
}
