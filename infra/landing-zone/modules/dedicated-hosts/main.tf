# One subscription's Azure Dedicated Hosts. DI-3.2.2 and DI-3.2.4.
#
# Microsoft's IL5 isolation guidance requires Azure Dedicated Host for virtual machines
# in US Gov Virginia and US Gov Arizona, so every KESTREL virtual machine and node pool
# runs on hosts that hold only KESTREL's workloads. A host group cannot be shared with
# an AKS node pool in another subscription, so each subscription owns its own.
#
# Each group places virtual machines automatically across its hosts. A group pinned to
# a zone holds that zone's hosts, as the hub's firewall pair needs. A regional group
# spreads its hosts over fault domains instead, as an AKS node pool needs.

resource "azurerm_resource_group" "hosts" {
  name     = "rg-${var.name}-hosts"
  location = var.location
  tags     = var.tags
}

resource "azurerm_dedicated_host_group" "this" {
  for_each                    = var.groups
  name                        = "hg-${var.name}-${each.key}"
  location                    = var.location
  resource_group_name         = azurerm_resource_group.hosts.name
  zone                        = each.value.zone
  platform_fault_domain_count = each.value.fault_domains
  automatic_placement_enabled = true
  tags                        = var.tags

  lifecycle {
    precondition {
      condition     = length(distinct([for h in values(var.hosts) : h.fault_domain if h.group == each.key])) == each.value.fault_domains
      error_message = "Every fault domain of the group needs a host, or a node pool cannot spread across them."
    }
  }
}

resource "azurerm_dedicated_host" "this" {
  for_each                = var.hosts
  name                    = "host-${var.name}-${each.key}"
  location                = var.location
  dedicated_host_group_id = azurerm_dedicated_host_group.this[each.value.group].id
  sku_name                = each.value.sku
  platform_fault_domain   = each.value.fault_domain
  auto_replace_on_failure = true
  tags                    = var.tags
}
