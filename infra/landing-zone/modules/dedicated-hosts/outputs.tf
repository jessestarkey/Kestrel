output "group_ids" {
  description = "Each host group's ID, by name."
  value       = { for k, g in azurerm_dedicated_host_group.this : k => g.id }
}
