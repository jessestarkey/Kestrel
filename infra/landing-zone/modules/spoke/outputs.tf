output "vnet_id" {
  description = "The spoke's virtual network, for the hub's reverse peering."
  value       = azurerm_virtual_network.this.id
}

output "subnet_ids" {
  description = "Subnet IDs, by name."
  value       = { for k, v in azurerm_subnet.this : k => v.id }
}

output "flow_log_ids" {
  description = "The VNet flow log, if the spoke has one."
  value       = azurerm_network_watcher_flow_log.vnet[*].id
}

output "nsg_rules" {
  description = "The NSG's rules, for the spoke root's tests."
  value       = azurerm_network_security_group.this.security_rule
}
