output "cluster_id" {
  value = azurerm_kubernetes_cluster.this.id
}

output "oidc_issuer_url" {
  description = "For workload identity federation."
  value       = azurerm_kubernetes_cluster.this.oidc_issuer_url
}
