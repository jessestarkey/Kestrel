output "initiative_ids" {
  description = "The initiative IDs, by name."
  value       = { for k, v in azurerm_policy_set_definition.this : k => v.id }
}

output "assignment_ids" {
  description = "The assignment IDs, by name."
  value       = { for k, v in azurerm_management_group_policy_assignment.this : k => v.id }
}
