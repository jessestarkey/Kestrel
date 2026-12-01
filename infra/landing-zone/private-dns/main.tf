# KESTREL's private DNS zones in Azure DNS. NE-3.4.1 and NE-3.4.2.
#
# Two kinds of zone live here. The private endpoint zones resolve each managed service
# to its private endpoint, using the names Microsoft publishes for Azure Government.
# The spoke zones hold each spoke's internal names under az.kestrel.mil, which is never
# delegated publicly. Every zone links only to Platform Prod's virtual network, where
# the Infoblox resolvers sit. Spokes resolve through those resolvers, never directly,
# and automatic registration is off, so only code adds records.

provider "azurerm" {
  features {}
  environment     = "usgovernment"
  subscription_id = var.subscription_id
}

resource "azurerm_resource_group" "dns" {
  name     = "rg-plat-prod-dns"
  location = var.location
  tags     = var.tags
}

locals {
  spoke_zones = { for s in var.spokes : s => "${s}.${var.internal_suffix}" }
  zones       = merge({ for z in var.private_endpoint_zones : z => z }, { for s, z in local.spoke_zones : z => z })
}

resource "azurerm_private_dns_zone" "this" {
  for_each            = local.zones
  name                = each.value
  resource_group_name = azurerm_resource_group.dns.name
  tags                = var.tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "resolvers" {
  for_each              = azurerm_private_dns_zone.this
  name                  = "link-plat-prod-resolvers"
  resource_group_name   = azurerm_resource_group.dns.name
  private_dns_zone_name = each.value.name
  virtual_network_id    = var.resolver_vnet_id
  registration_enabled  = false
  tags                  = var.tags
}

output "private_endpoint_zone_ids" {
  description = "Each private endpoint zone's ID, by name, for the modules that create endpoints."
  value       = { for z in var.private_endpoint_zones : z => azurerm_private_dns_zone.this[z].id }
}

output "spoke_zone_ids" {
  value = { for s, z in local.spoke_zones : s => azurerm_private_dns_zone.this[z].id }
}
