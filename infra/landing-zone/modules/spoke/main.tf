# One KESTREL spoke: its own resource group and virtual network, peered only to the
# cloud hub, with every subnet's traffic routed through the hub firewall and denied
# inbound unless a team's mapped flow allows it. The hub builds the reverse peering.

resource "azurerm_resource_group" "network" {
  name     = "rg-${var.name}-network"
  location = var.location
  tags     = var.tags
}

resource "azurerm_virtual_network" "this" {
  name                = "vnet-${var.name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.network.name
  address_space       = [var.address_space]
  dns_servers         = var.dns_servers
  tags                = var.tags
}

resource "azurerm_subnet" "this" {
  for_each                          = var.subnets
  name                              = "snet-${each.key}"
  resource_group_name               = azurerm_resource_group.network.name
  virtual_network_name              = azurerm_virtual_network.this.name
  address_prefixes                  = [each.value]
  default_outbound_access_enabled   = false
  private_endpoint_network_policies = "Enabled"

  # A managed service that needs its own subnet gets it by delegation. NE-2.2.1.
  dynamic "delegation" {
    for_each = contains(keys(var.delegations), each.key) ? [var.delegations[each.key]] : []
    content {
      name = "delegation"
      service_delegation {
        name = delegation.value
      }
    }
  }
}

# Every subnet sends everything leaving it to the hub firewall, which inspects
# east-west and north-south traffic alike. Learned routes cannot bypass it.
resource "azurerm_route_table" "this" {
  name                          = "rt-${var.name}"
  location                      = var.location
  resource_group_name           = azurerm_resource_group.network.name
  bgp_route_propagation_enabled = false
  tags                          = var.tags

  route {
    name                   = "default-via-hub"
    address_prefix         = "0.0.0.0/0"
    next_hop_type          = "VirtualAppliance"
    next_hop_in_ip_address = var.hub_firewall_ip
  }
}

resource "azurerm_subnet_route_table_association" "this" {
  for_each       = azurerm_subnet.this
  subnet_id      = each.value.id
  route_table_id = azurerm_route_table.this.id
}

# Inbound is denied unless a rule above the last one allows it. The rules come from
# infra/network/flows.yaml through build_flows.py: the platform's own needs, the flows
# between this spoke's subnets, and the rule base's allow rules into it. Each vault in
# the spoke's endpoint subnet comes first, admitted from its own users and denied to every
# other source, so no wider rule below can reach it. NE-1.5.2 and DA-3.11.1.
resource "azurerm_network_security_group" "this" {
  name                = "nsg-${var.name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.network.name
  tags                = var.tags

  dynamic "security_rule" {
    for_each = var.inbound_rules
    content {
      name                         = security_rule.value.name
      priority                     = security_rule.value.priority
      direction                    = "Inbound"
      access                       = security_rule.value.access
      protocol                     = security_rule.value.protocol
      source_port_range            = "*"
      source_address_prefix        = length(security_rule.value.sources) == 1 ? security_rule.value.sources[0] : null
      source_address_prefixes      = length(security_rule.value.sources) > 1 ? security_rule.value.sources : null
      destination_address_prefix   = length(security_rule.value.destinations) == 1 ? security_rule.value.destinations[0] : null
      destination_address_prefixes = length(security_rule.value.destinations) > 1 ? security_rule.value.destinations : null
      destination_port_range       = length(security_rule.value.ports) == 1 ? security_rule.value.ports[0] : null
      destination_port_ranges      = length(security_rule.value.ports) > 1 ? security_rule.value.ports : null
    }
  }

  security_rule {
    name                       = "deny-all-inbound"
    priority                   = 4096
    direction                  = "Inbound"
    access                     = "Deny"
    protocol                   = "*"
    source_port_range          = "*"
    destination_port_range     = "*"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

resource "azurerm_subnet_network_security_group_association" "this" {
  for_each                  = azurerm_subnet.this
  subnet_id                 = each.value.id
  network_security_group_id = azurerm_network_security_group.this.id
}

resource "azurerm_virtual_network_peering" "to_hub" {
  name                      = "peer-${var.name}-to-hub"
  resource_group_name       = azurerm_resource_group.network.name
  virtual_network_name      = azurerm_virtual_network.this.name
  remote_virtual_network_id = var.hub_vnet_id
  allow_forwarded_traffic   = true
  allow_gateway_transit     = false
  use_remote_gateways       = false
}

resource "azurerm_monitor_diagnostic_setting" "nsg" {
  name                       = "to-security-logging"
  target_resource_id         = azurerm_network_security_group.this.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category_group = "allLogs"
  }
}

# The spoke's VNet flow log: every conversation's addresses, ports, protocol, counts, and
# disposition, written to Platform Prod's flow log storage and sent through traffic
# analytics to the security workspace. DE-2.7.1.
resource "azurerm_network_watcher_flow_log" "vnet" {
  count                = var.flow_log == null ? 0 : 1
  name                 = "fl-${var.name}"
  network_watcher_name = "NetworkWatcher_${var.location}"
  resource_group_name  = "NetworkWatcherRG"
  target_resource_id   = azurerm_virtual_network.this.id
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
