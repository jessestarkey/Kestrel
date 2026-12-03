output "cluster_id" {
  value = azurerm_kubernetes_cluster.this.id
}

output "oidc_issuer_url" {
  description = "For workload identity federation."
  value       = azurerm_kubernetes_cluster.this.oidc_issuer_url
}

output "workload_client_ids" {
  description = "Each workload identity's client ID, which the pipeline writes into its service account's annotation."
  value       = { for k, v in azurerm_user_assigned_identity.workload : k => v.client_id }
}

output "workload_principal_ids" {
  description = "Each workload identity's principal ID, for the grants and roles the register gives it."
  value       = { for k, v in azurerm_user_assigned_identity.workload : k => v.principal_id }
}
