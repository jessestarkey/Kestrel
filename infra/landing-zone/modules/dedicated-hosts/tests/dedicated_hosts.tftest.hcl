# Tests for the dedicated host module, against a mock provider so they need no tenant.
# Run from this directory: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_dedicated_host_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-hosts/providers/Microsoft.Compute/hostGroups/hg-mt1-prod-nodes" }
  }
}

# Mission Team 1 Prod's hosts, from spokes/mt1-prod.tfvars.
variables {
  name     = "mt1-prod"
  location = "usgovvirginia"
  groups   = { nodes = { fault_domains = 2 } }
  hosts = {
    nodes-1 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 0 }
    nodes-2 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 1 }
  }
  tags = { owner-team = "Mission Team 1" }
}

run "groups_place_virtual_machines_on_their_own_hosts" {
  command = plan

  assert {
    condition     = alltrue([for g in values(azurerm_dedicated_host_group.this) : g.automatic_placement_enabled])
    error_message = "Each group places virtual machines and node pools on its hosts automatically."
  }
  assert {
    condition     = alltrue([for h in values(azurerm_dedicated_host.this) : h.auto_replace_on_failure])
    error_message = "A failed host is replaced, so capacity returns without a manual step."
  }
}

run "a_group_missing_a_fault_domain_host_is_refused" {
  command = plan

  variables {
    hosts = { nodes-1 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 0 } }
  }

  expect_failures = [azurerm_dedicated_host_group.this]
}

run "an_unapproved_host_sku_is_refused" {
  command = plan

  variables {
    hosts = { nodes-1 = { group = "nodes", sku = "Fsv2-Type2", fault_domain = 0 } }
  }

  expect_failures = [var.hosts]
}

run "a_zonal_group_with_several_fault_domains_is_refused" {
  command = plan

  variables {
    groups = { fw = { zone = "1", fault_domains = 2 } }
    hosts  = {}
  }

  expect_failures = [var.groups]
}

run "a_region_outside_the_authorization_is_refused" {
  command = plan

  variables {
    location = "eastus"
  }

  expect_failures = [var.location]
}
