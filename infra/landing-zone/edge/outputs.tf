output "gateway_principal_id" {
  description = "The gateway identity's principal ID, which the pipeline writes to workload_principal_ids in spokes/common.tfvars, so the DMZ spoke grants it its two secrets."
  value       = azurerm_user_assigned_identity.gateway.principal_id
}
