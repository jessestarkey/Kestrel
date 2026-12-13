# KESTREL's cloud hub. NE-2.4.1 to NE-2.4.4.
#
# The hub holds the VM-Series pair every spoke routes through. Each spoke peers only
# with the hub, and the hub builds the reverse peerings here. The pair sits behind an
# internal load balancer with HA ports, whose address is the next hop in every spoke's
# route table. Routes on the gateway subnet send traffic arriving over the circuits to
# the same load balancer, so nothing reaches a spoke without passing the firewalls.
# Nothing here has a public IP address. Outbound traffic leaves over the circuits to
# the Boundary Cloud Access Point. The firewalls take their policy from Panorama, built
# by infra/network/panorama.

provider "azurerm" {
  features {}
  environment     = "usgovernment"
  subscription_id = var.subscription_id
}

resource "azurerm_resource_group" "hub" {
  name     = "rg-hub-network"
  location = var.location
  tags     = var.tags
}

resource "azurerm_virtual_network" "hub" {
  name                = "vnet-hub"
  location            = var.location
  resource_group_name = azurerm_resource_group.hub.name
  address_space       = [var.address_space]
  dns_servers         = var.dns_servers
  tags                = var.tags
}

resource "azurerm_subnet" "this" {
  for_each                        = var.subnets
  name                            = each.key
  resource_group_name             = azurerm_resource_group.hub.name
  virtual_network_name            = azurerm_virtual_network.hub.name
  address_prefixes                = [each.value]
  default_outbound_access_enabled = false
}

# The firewall pair sits behind one internal address, the spokes' next hop.
resource "azurerm_lb" "firewalls" {
  name                = "lb-hub-firewalls"
  location            = var.location
  resource_group_name = azurerm_resource_group.hub.name
  sku                 = "Standard"
  tags                = var.tags

  frontend_ip_configuration {
    name                          = "trust"
    subnet_id                     = azurerm_subnet.this["trust"].id
    private_ip_address_allocation = "Static"
    private_ip_address            = var.firewall_ip
    zones                         = ["1", "2", "3"]
  }
}

resource "azurerm_lb_backend_address_pool" "trust" {
  name            = "firewall-trust"
  loadbalancer_id = azurerm_lb.firewalls.id
}

resource "azurerm_lb_probe" "firewalls" {
  name            = "firewall-health"
  loadbalancer_id = azurerm_lb.firewalls.id
  protocol        = "Tcp"
  port            = 443
}

resource "azurerm_lb_rule" "ha_ports" {
  name                           = "ha-ports"
  loadbalancer_id                = azurerm_lb.firewalls.id
  protocol                       = "All"
  frontend_port                  = 0
  backend_port                   = 0
  frontend_ip_configuration_name = "trust"
  backend_address_pool_ids       = [azurerm_lb_backend_address_pool.trust.id]
  probe_id                       = azurerm_lb_probe.firewalls.id
  load_distribution              = "SourceIPProtocol"
}

# Each firewall runs on a dedicated host in its own zone, since IL5 requires Azure
# Dedicated Host for virtual machines in the US Gov regions.
module "hosts" {
  source   = "../modules/dedicated-hosts"
  name     = "hub"
  location = var.location
  groups   = { for fw, zone in local.firewalls : "zone${zone}" => { zone = zone, fault_domains = 1 } }
  hosts    = { for fw, zone in local.firewalls : "zone${zone}" => { group = "zone${zone}", sku = var.host_sku, fault_domain = 0 } }
  tags     = var.tags
}

# The hub's own vault, whose private endpoint sits in Platform Prod's endpoint subnet,
# and its recovery vault in US Gov Arizona. They hold the firewall disk key, imported
# from the nShield HSMs like every customer-managed key (KMP, Section 3). DA-2.4.1.
module "key_vault" {
  source                      = "../modules/key-vault"
  spoke_name                  = "hub"
  private_ip_address          = trimsuffix(local.vault_addresses["kv-kestrel-hub"], "/32")
  location                    = var.location
  tenant_id                   = var.tenant_id
  private_endpoint_subnet_id  = var.vault_private_endpoint_subnet_id
  vault_private_dns_zone_id   = var.vault_private_dns_zone_id
  log_analytics_workspace_id  = var.log_analytics_workspace_id
  tier0_admin_group_object_id = var.tier0_admin_group_object_id
  tags                        = var.tags
}

module "recovery_vault" {
  source                      = "../modules/key-vault"
  spoke_name                  = "hub-dr"
  vault_name                  = "kv-kdr-hub"
  private_ip_address          = trimsuffix(local.vault_addresses["kv-kdr-hub"], "/32")
  location                    = "usgovarizona"
  tenant_id                   = var.tenant_id
  private_endpoint_subnet_id  = var.recovery_private_endpoint_subnet_id
  vault_private_dns_zone_id   = var.vault_private_dns_zone_id
  log_analytics_workspace_id  = var.log_analytics_workspace_id
  tier0_admin_group_object_id = var.tier0_admin_group_object_id
  tags                        = var.tags
}

# The firewalls' disks are encrypted under the hub's imported disk key, and follow its
# rotation.
resource "azurerm_disk_encryption_set" "firewalls" {
  name                      = "des-hub-firewalls"
  location                  = var.location
  resource_group_name       = azurerm_resource_group.hub.name
  key_vault_key_id          = "${trimsuffix(module.key_vault.vault_uri, "/")}/keys/fw-disks"
  auto_key_rotation_enabled = true
  tags                      = var.tags

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_role_assignment" "firewall_disk_key" {
  scope                = "${module.key_vault.vault_id}/keys/fw-disks"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_disk_encryption_set.firewalls.identity[0].principal_id
  principal_type       = "ServicePrincipal"
}

locals {
  # Each vault's fixed endpoint address, from the rule base. DA-3.11.1.
  vault_addresses = yamldecode(file("${path.module}/../../network/rulebase.yaml")).addresses
  firewalls       = { fw1 = "1", fw2 = "2" }
  nic_roles = {
    management = { subnet = "management", forwarding = false }
    untrust    = { subnet = "untrust", forwarding = true }
    trust      = { subnet = "trust", forwarding = true }
  }
  nics = merge([for fw, zone in local.firewalls : { for role, n in local.nic_roles : "${fw}-${role}" => merge(n, { fw = fw }) }]...)
}

resource "azurerm_network_interface" "firewall" {
  for_each                       = local.nics
  name                           = "nic-hub-${each.key}"
  location                       = var.location
  resource_group_name            = azurerm_resource_group.hub.name
  ip_forwarding_enabled          = each.value.forwarding
  accelerated_networking_enabled = each.value.subnet != "management"
  tags                           = var.tags

  ip_configuration {
    name                          = "primary"
    subnet_id                     = azurerm_subnet.this[each.value.subnet].id
    private_ip_address_allocation = "Dynamic"
  }
}

resource "azurerm_network_interface_backend_address_pool_association" "trust" {
  for_each                = local.firewalls
  network_interface_id    = azurerm_network_interface.firewall["${each.key}-trust"].id
  ip_configuration_name   = "primary"
  backend_address_pool_id = azurerm_lb_backend_address_pool.trust.id
}

# VM-Series from the Azure Government Marketplace. The inherited control check
# (GV-5.12) confirms this offer and SKU there before the first build.
resource "azurerm_linux_virtual_machine" "firewall" {
  for_each                        = local.firewalls
  name                            = "vm-hub-${each.key}"
  location                        = var.location
  resource_group_name             = azurerm_resource_group.hub.name
  zone                            = each.value
  dedicated_host_group_id         = module.hosts.group_ids["zone${each.value}"]
  size                            = var.firewall_size
  admin_username                  = "kestreladmin"
  disable_password_authentication = true
  encryption_at_host_enabled      = true
  custom_data                     = base64encode(var.bootstrap)
  tags                            = var.tags
  network_interface_ids = [
    azurerm_network_interface.firewall["${each.key}-management"].id,
    azurerm_network_interface.firewall["${each.key}-untrust"].id,
    azurerm_network_interface.firewall["${each.key}-trust"].id,
  ]

  admin_ssh_key {
    username   = "kestreladmin"
    public_key = var.admin_ssh_public_key
  }

  os_disk {
    caching                = "ReadWrite"
    storage_account_type   = "Premium_LRS"
    disk_encryption_set_id = azurerm_disk_encryption_set.firewalls.id
  }

  source_image_reference {
    publisher = "paloaltonetworks"
    offer     = "vmseries-flex"
    sku       = "byol"
    version   = var.vmseries_version
  }

  plan {
    publisher = "paloaltonetworks"
    product   = "vmseries-flex"
    name      = "byol"
  }
}

# The hub's side of each spoke's peering. Spokes do not use the hub's gateway, so
# circuit routes reach them only through the firewalls' routes below.
resource "azurerm_virtual_network_peering" "to_spoke" {
  for_each                  = var.spokes
  name                      = "peer-hub-to-${each.key}"
  resource_group_name       = azurerm_resource_group.hub.name
  virtual_network_name      = azurerm_virtual_network.hub.name
  remote_virtual_network_id = "/subscriptions/${each.value.subscription_id}/resourceGroups/rg-${each.key}-network/providers/Microsoft.Network/virtualNetworks/vnet-${each.key}"
  allow_forwarded_traffic   = true
  allow_gateway_transit     = false
  use_remote_gateways       = false
}

# Traffic arriving over the circuits goes to the firewalls before any spoke.
resource "azurerm_route_table" "gateway" {
  name                = "rt-hub-gateway"
  location            = var.location
  resource_group_name = azurerm_resource_group.hub.name
  tags                = var.tags

  dynamic "route" {
    for_each = var.spokes
    content {
      name                   = "to-${route.key}-via-firewalls"
      address_prefix         = route.value.address_space
      next_hop_type          = "VirtualAppliance"
      next_hop_in_ip_address = var.firewall_ip
    }
  }
}

resource "azurerm_subnet_route_table_association" "gateway" {
  subnet_id      = azurerm_subnet.this["GatewaySubnet"].id
  route_table_id = azurerm_route_table.gateway.id
}

output "firewall_ip" {
  value = var.firewall_ip
}

# The hub's VNet flow log, like every spoke's. DE-2.7.1.
resource "azurerm_network_watcher_flow_log" "hub" {
  name                 = "fl-hub"
  network_watcher_name = "NetworkWatcher_${var.location}"
  resource_group_name  = "NetworkWatcherRG"
  target_resource_id   = azurerm_virtual_network.hub.id
  storage_account_id   = var.flow_log.storage_account_id
  enabled              = true
  version              = 2
  tags                 = var.tags

  retention_policy {
    enabled = true
    days    = 30
  }

  traffic_analytics {
    enabled               = true
    workspace_id          = var.flow_log.workspace_id
    workspace_region      = var.flow_log.workspace_region
    workspace_resource_id = var.flow_log.workspace_resource_id
    interval_in_minutes   = 10
  }
}
