output "vnet_id" {
  description = "The spoke's virtual network, for the hub's reverse peering."
  value       = azurerm_virtual_network.this.id
}

output "subnet_ids" {
  description = "Subnet IDs, by name."
  value       = { for k, v in azurerm_subnet.this : k => v.id }
}
