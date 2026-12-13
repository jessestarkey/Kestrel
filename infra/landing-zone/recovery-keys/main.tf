# The recovery key network in the second IL5 region, US Gov Arizona. DA-3.5.1.
#
# Each spoke keeps a recovery vault in Arizona holding the same customer-managed keys
# as its own vault, so a recovery never waits on a key (KMP, Section 2). Those vaults
# are reached only through private endpoints in this one small network. It is built
# like any spoke: peered only with the cloud hub, routed through the hub firewalls, and
# closed to inbound traffic. Its traffic is the key import job over flow F42, and the
# backup copies the immutable backup store takes over F20 and F49. When the spokes are
# rebuilt in Arizona, they find their keys and their backups already in place.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

module "network" {
  source                     = "../modules/spoke"
  name                       = "recovery-keys"
  location                   = "usgovarizona"
  address_space              = var.address_space
  subnets                    = { private-endpoints = var.private_endpoint_prefix }
  dns_servers                = var.dns_servers
  hub_vnet_id                = var.hub_vnet_id
  hub_firewall_ip            = var.hub_firewall_ip
  log_analytics_workspace_id = var.log_analytics_workspace_id
  inbound_rules              = yamldecode(file("${path.module}/../../network/nsg-rules.yaml"))["recovery-keys"]
  tags                       = var.tags
}

output "private_endpoint_subnet_id" {
  description = "Where each spoke's recovery vault puts its private endpoint."
  value       = module.network.subnet_ids["private-endpoints"]
}
